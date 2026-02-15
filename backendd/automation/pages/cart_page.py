from __future__ import annotations

import re

from automation.base_page import BasePage
from automation.retry import with_retry
from automation.selectors import CartSelectors
from domain.models import CartItem
from observability.logger import get_logger

log = get_logger(__name__)


class CartPage(BasePage):
    @with_retry(max_attempts=3)
    async def get_cart_items(self) -> list[CartItem]:
        """Navigate to cart page and scrape cart contents."""
        await self.navigate("/view_cart")
        await self.dismiss_consent()

        try:
            await self.page.wait_for_selector(CartSelectors.CART_TABLE, timeout=5000)
        except Exception:
            return []

        rows = await self.page.query_selector_all(CartSelectors.CART_ROW)

        items = []
        for row in rows:
            name_el = await row.query_selector(CartSelectors.ITEM_NAME)
            price_el = await row.query_selector(CartSelectors.ITEM_PRICE)
            qty_el = await row.query_selector(CartSelectors.ITEM_QUANTITY)
            total_el = await row.query_selector(CartSelectors.ITEM_TOTAL)

            name = (await name_el.text_content()).strip() if name_el else ""
            price_text = (await price_el.text_content()).strip() if price_el else "Rs. 0"
            qty_text = (await qty_el.text_content()).strip() if qty_el else "1"
            total_text = (await total_el.text_content()).strip() if total_el else "Rs. 0"

            # Extract product ID from the name link href
            item_id = ""
            if name_el:
                href = await name_el.get_attribute("href")
                if href:
                    match = re.search(r"/product_details/(\d+)", href)
                    if match:
                        item_id = match.group(1)

            if name:
                items.append(
                    CartItem(
                        id=item_id or name.lower().replace(" ", "-"),
                        title=name,
                        price=price_text,
                        quantity=int(qty_text) if qty_text.isdigit() else 1,
                        total=total_text,
                    )
                )

        log.info("cart_items_scraped", count=len(items))
        return items

    @with_retry(max_attempts=3)
    async def verify_cart_has_items(self) -> bool:
        """Check if the cart has at least one item."""
        await self.navigate("/view_cart")
        await self.dismiss_consent()
        try:
            await self.page.wait_for_selector(CartSelectors.CART_ROW, timeout=5000)
            rows = await self.page.query_selector_all(CartSelectors.CART_ROW)
            return len(rows) > 0
        except Exception:
            return False

    async def proceed_to_checkout(self) -> None:
        """Click the checkout button on the cart page."""
        await self.dismiss_consent()
        await self.page.wait_for_selector(CartSelectors.CHECKOUT_BUTTON, timeout=5000)
        await self.page.click(CartSelectors.CHECKOUT_BUTTON)

        # Handle login/register modal if not logged in
        try:
            register_link = await self.page.wait_for_selector(
                'a[href="/login"]:has-text("Register / Login")', timeout=2000
            )
            if register_link:
                log.info("not_logged_in_redirect_to_login")
                await register_link.click()
                return
        except Exception:
            pass

        # Wait for checkout page to fully load
        await self.page.wait_for_load_state("networkidle")

    async def remove_item(self, product_id: str) -> None:
        """Remove an item from the cart by product ID."""
        rows = await self.page.query_selector_all(CartSelectors.CART_ROW)
        for row in rows:
            row_id = await row.get_attribute("id")
            if row_id and product_id in row_id:
                delete_btn = await row.query_selector(CartSelectors.DELETE_BUTTON)
                if delete_btn:
                    await delete_btn.click()
                    await self.page.wait_for_timeout(1000)
                    break
