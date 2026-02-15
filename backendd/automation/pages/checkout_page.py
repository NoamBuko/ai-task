from __future__ import annotations

from automation.base_page import BasePage
from automation.retry import with_retry
from automation.selectors import CheckoutSelectors
from domain.exceptions import CheckoutFailed
from observability.logger import get_logger

log = get_logger(__name__)


class CheckoutPage(BasePage):
    @with_retry(max_attempts=3)
    async def place_order(self) -> None:
        """On the checkout page, click Place Order to proceed to payment."""
        await self.dismiss_consent()

        # Scroll to bottom so the Place Order link is in view
        await self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        await self.page.wait_for_timeout(500)
        await self.dismiss_consent()

        # Try primary selector, then fall back to text-based
        link = await self.page.query_selector(CheckoutSelectors.PLACE_ORDER_LINK)
        if not link:
            link = await self.page.query_selector('a:has-text("Place Order")')

        if not link:
            # Last resort: wait with longer timeout
            try:
                link = await self.page.wait_for_selector(
                    CheckoutSelectors.PLACE_ORDER_LINK, timeout=10000
                )
            except Exception:
                raise CheckoutFailed("Place Order link not found on checkout page")

        await link.click()
        await self.page.wait_for_load_state("domcontentloaded")
        log.info("place_order_clicked")
