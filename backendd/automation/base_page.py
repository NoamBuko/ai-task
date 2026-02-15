from __future__ import annotations

import time
from pathlib import Path

from playwright.async_api import Page

from config import settings
from domain.enums import StepName
from automation.selectors import CommonSelectors
from observability.logger import get_logger

log = get_logger(__name__)


class BasePage:
    """Base class for all Page Object Models."""

    def __init__(self, page: Page, run_manager=None, run_id: str | None = None):
        self.page = page
        self._run_manager = run_manager
        self._run_id = run_id

    async def navigate(self, path: str = "") -> None:
        url = f"{settings.BASE_URL}{path}"
        await self.page.goto(url, wait_until="domcontentloaded")
        log.info("navigated", url=url)

    async def dismiss_consent(self) -> None:
        """Dismiss cookie consent popup if present."""
        try:
            consent = await self.page.query_selector(CommonSelectors.CONSENT_BUTTON)
            if consent:
                await consent.click()
                await self.page.wait_for_timeout(500)
        except Exception:
            pass

    async def dismiss_modal(self) -> None:
        """Dismiss the 'Added to cart' modal by clicking Continue Shopping."""
        try:
            btn = await self.page.wait_for_selector(
                CommonSelectors.MODAL_CONTINUE, timeout=3000
            )
            if btn:
                await btn.click()
                await self.page.wait_for_timeout(300)
        except Exception:
            pass

    async def take_screenshot(self, name: str) -> str:
        screenshot_dir = Path(settings.SCREENSHOT_DIR)
        screenshot_dir.mkdir(exist_ok=True)
        filepath = screenshot_dir / f"{name}.png"
        await self.page.screenshot(path=str(filepath), full_page=True)
        log.info("screenshot_taken", path=str(filepath))
        return f"{name}.png"

    async def emit_step(
        self,
        step: StepName,
        status: str = "started",
        detail: str = "",
        error: str | None = None,
        duration_ms: float | None = None,
    ) -> None:
        if self._run_manager and self._run_id:
            await self._run_manager.emit_step(
                self._run_id,
                step=step,
                status=status,
                detail=detail,
                error=error,
                duration_ms=duration_ms,
            )

    async def run_step(self, step: StepName, coro, detail: str = ""):
        """Execute an async operation wrapped in step tracing."""
        await self.emit_step(step, status="started", detail=detail)
        start = time.monotonic()
        try:
            result = await coro
            elapsed = (time.monotonic() - start) * 1000
            await self.emit_step(
                step, status="completed", detail=detail, duration_ms=elapsed
            )
            return result
        except Exception as e:
            elapsed = (time.monotonic() - start) * 1000
            await self.emit_step(
                step, status="failed", error=str(e), duration_ms=elapsed
            )
            raise
