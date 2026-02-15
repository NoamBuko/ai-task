from playwright.async_api import Browser, BrowserContext, Playwright, async_playwright

from config import settings
from observability.logger import get_logger

log = get_logger(__name__)


class BrowserManager:
    """Manages a single browser instance across the application lifetime."""

    def __init__(self):
        self._playwright: Playwright | None = None
        self._browser: Browser | None = None

    async def start(self) -> None:
        self._playwright = await async_playwright().start()
        self._browser = await self._playwright.chromium.launch(
            headless=settings.HEADLESS
        )
        log.info("browser_started", headless=settings.HEADLESS)

    async def stop(self) -> None:
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()
        log.info("browser_stopped")

    async def new_context(self) -> BrowserContext:
        if not self._browser:
            raise RuntimeError("Browser not started")
        context = await self._browser.new_context()
        context.set_default_navigation_timeout(settings.TIMEOUT_MS)
        context.set_default_timeout(settings.TIMEOUT_MS)
        return context


browser_manager = BrowserManager()
