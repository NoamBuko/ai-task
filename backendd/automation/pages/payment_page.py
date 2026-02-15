from __future__ import annotations

from automation.base_page import BasePage
from automation.retry import with_retry
from automation.selectors import PaymentSelectors
from domain.exceptions import PaymentFailed
from observability.logger import get_logger

log = get_logger(__name__)


class PaymentPage(BasePage):
    @with_retry(max_attempts=3)
    async def fill_payment_and_submit(
        self,
        name_on_card: str,
        card_number: str,
        cvc: str,
        expiry_month: str,
        expiry_year: str,
    ) -> str:
        """Fill payment form and submit. Returns confirmation message."""
        await self.dismiss_consent()

        await self.page.wait_for_selector(PaymentSelectors.NAME_ON_CARD, timeout=10000)

        await self.page.fill(PaymentSelectors.NAME_ON_CARD, name_on_card)
        await self.page.fill(PaymentSelectors.CARD_NUMBER, card_number)
        await self.page.fill(PaymentSelectors.CVC, cvc)
        await self.page.fill(PaymentSelectors.EXPIRY_MONTH, expiry_month)
        await self.page.fill(PaymentSelectors.EXPIRY_YEAR, expiry_year)

        await self.page.click(PaymentSelectors.SUBMIT_BUTTON)

        # Wait for confirmation
        await self.page.wait_for_load_state("domcontentloaded")
        await self.page.wait_for_timeout(2000)

        # Try to get success message — it may be on the same page or a new page
        try:
            success_el = await self.page.wait_for_selector(
                PaymentSelectors.SUCCESS_MESSAGE, timeout=5000
            )
            if success_el:
                msg = await success_el.text_content()
                log.info("payment_success", message=msg)
                return msg.strip() if msg else "Order Placed!"
        except Exception:
            pass

        # Check if we landed on order confirmation page
        body_text = await self.page.text_content("body")
        if body_text and "order" in body_text.lower() and (
            "placed" in body_text.lower() or "confirmed" in body_text.lower()
        ):
            log.info("payment_success_from_body")
            return "Order Placed Successfully!"

        raise PaymentFailed("Payment confirmation not found")

    async def take_confirmation_screenshot(self, run_id: str) -> str:
        return await self.take_screenshot(f"payment-{run_id}")
