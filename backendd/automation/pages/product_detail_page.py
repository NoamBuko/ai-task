from __future__ import annotations

from automation.base_page import BasePage
from automation.retry import with_retry
from automation.selectors import ProductDetailSelectors
from observability.logger import get_logger

log = get_logger(__name__)


class ProductDetailPage(BasePage):
    @with_retry(max_attempts=3)
    async def add_to_cart(self, product_id: str) -> None:
        """Navigate to product detail page and add to cart."""
        await self.navigate(f"/product_details/{product_id}")
        await self.dismiss_consent()

        await self.page.wait_for_selector(ProductDetailSelectors.ADD_TO_CART)
        await self.page.click(ProductDetailSelectors.ADD_TO_CART)

        await self.dismiss_modal()
        log.info("product_added_to_cart", product_id=product_id)
