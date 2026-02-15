from __future__ import annotations

import asyncio
import uuid
from datetime import datetime, timezone
from typing import Any, AsyncGenerator

from domain.enums import RunState, StepName
from domain.models import StepTrace
from observability.logger import get_logger

log = get_logger(__name__)


class RunData:
    def __init__(self, run_id: str):
        self.run_id = run_id
        self.state: RunState = RunState.PENDING
        self.steps: list[StepTrace] = []
        self.result: Any = None
        self.error: str | None = None
        self.queue: asyncio.Queue[dict | None] = asyncio.Queue()


class RunManager:
    """In-memory manager for automation run state and SSE events."""

    def __init__(self):
        self._runs: dict[str, RunData] = {}

    def create_run(self) -> str:
        run_id = uuid.uuid4().hex[:12]
        self._runs[run_id] = RunData(run_id)
        log.info("run_created", run_id=run_id)
        return run_id

    def get_run(self, run_id: str) -> RunData | None:
        return self._runs.get(run_id)

    async def emit_step(
        self,
        run_id: str,
        step: StepName,
        status: str = "started",
        detail: str = "",
        error: str | None = None,
        duration_ms: float | None = None,
    ) -> None:
        run = self._runs.get(run_id)
        if not run:
            return

        trace = StepTrace(
            step=step,
            status=status,
            detail=detail,
            error=error,
            duration_ms=duration_ms,
        )
        run.steps.append(trace)

        event = {
            "step": step.value,
            "status": status,
            "detail": detail,
            "error": error,
            "duration_ms": duration_ms,
            "timestamp": trace.timestamp.isoformat(),
        }
        await run.queue.put(event)
        log.info("step_emitted", run_id=run_id, step=step.value, status=status)

    async def mark_running(self, run_id: str) -> None:
        run = self._runs.get(run_id)
        if run:
            run.state = RunState.RUNNING

    async def complete_run(
        self, run_id: str, result: Any = None, error: str | None = None
    ) -> None:
        run = self._runs.get(run_id)
        if not run:
            return

        if error:
            run.state = RunState.FAILED
            run.error = error
        else:
            run.state = RunState.SUCCESS

        run.result = result

        # Signal end of stream
        await run.queue.put(
            {"step": "done", "status": run.state.value, "error": error}
        )
        await run.queue.put(None)  # Sentinel to end SSE

        log.info(
            "run_completed",
            run_id=run_id,
            state=run.state.value,
            error=error,
        )

    async def event_stream(self, run_id: str) -> AsyncGenerator[dict, None]:
        run = self._runs.get(run_id)
        if not run:
            return

        # Replay existing steps
        for trace in run.steps:
            yield {
                "step": trace.step.value,
                "status": trace.status,
                "detail": trace.detail,
                "error": trace.error,
                "duration_ms": trace.duration_ms,
                "timestamp": trace.timestamp.isoformat(),
            }

        # If already completed, don't wait
        if run.state in (RunState.SUCCESS, RunState.FAILED):
            yield {
                "step": "done",
                "status": run.state.value,
                "error": run.error,
            }
            return

        # Stream live events
        while True:
            event = await run.queue.get()
            if event is None:
                break
            yield event


run_manager = RunManager()
