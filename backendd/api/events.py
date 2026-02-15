from __future__ import annotations

import json

from fastapi import APIRouter, HTTPException
from sse_starlette.sse import EventSourceResponse

from services.run_manager import run_manager

router = APIRouter(prefix="/api/events", tags=["events"])


@router.get("/{run_id}")
async def event_stream(run_id: str):
    run = run_manager.get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")

    async def generate():
        async for event in run_manager.event_stream(run_id):
            yield {"event": "step", "data": json.dumps(event)}

    return EventSourceResponse(generate())
