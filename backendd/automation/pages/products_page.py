from __future__ import annotations

import re

from automation.base_page import BasePage
from automation.retry import with_retry
from automation.selectors import ProductsPageSelectors
from config import settings
from domain.models import Product
from observability.logger import get_logger

log = get_logger(__name__)


class ProductsPage(BasePage):
    @with_retry(max_attempts=3)
    async def search_products(self, query: str) -> None:
        """Navigate to products page and submit a search query."""
        await self.navigate("/products")
        await self.dismiss_consent()

        await self.page.wait_for_selector(ProductsPageSelectors.SEARCH_INPUT)
        await self.page.fill(ProductsPageSelectors.SEARCH_INPUT, query)
        await self.page.click(ProductsPageSelectors.SEARCH_BUTTON)

        # Wait for results to load
        await self.page.wait_for_timeout(1500)
        log.info("search_submitted", query=query)

    @with_retry(max_attempts=3)
    async def scrape_products(self) -> list[Product]:
        """Scrape product cards from the current page."""
        await self.page.wait_for_selector(
            ProductsPageSelectors.PRODUCT_CARD, timeout=10000
        )
        cards = await self.page.query_selector_all(
            ProductsPageSelectors.PRODUCT_CARD
        )

        products = []
        for card in cards:
            name_el = await card.query_selector(ProductsPageSelectors.PRODUCT_NAME)
            price_el = await card.query_selector(ProductsPageSelectors.PRODUCT_PRICE)
            link_el = await card.query_selector(ProductsPageSelectors.VIEW_PRODUCT_LINK)

            name = (await name_el.text_content()).strip() if name_el else ""
            price_text = (await price_el.text_content()).strip() if price_el else "Rs. 0"
            href = await link_el.get_attribute("href") if link_el else ""

            # Extract product ID from href like /product_details/1
            product_id = ""
            if href:
                match = re.search(r"/product_details/(\d+)", href)
                if match:
                    product_id = match.group(1)

            image_url = ""
            img_el = await card.query_selector("img")
            if img_el:
                src = await img_el.get_attribute("src")
                if src:
                    if src.startswith("/"):
                        image_url = f"{settings.BASE_URL}{src}"
                    else:
                        image_url = src

            product_url = f"{settings.BASE_URL}{href}" if href else ""

            if name and product_id:
                products.append(
                    Product(
                        id=product_id,
                        title=name,
                        price=price_text,
                        image_url=image_url,
                        product_url=product_url,
                    )
                )

        log.info("products_scraped", count=len(products))
        return products

    @with_retry(max_attempts=3)
    async def scrape_all_products(self) -> list[Product]:
        """Navigate to products page and scrape all products (no search)."""
        await self.navigate("/products")
        await self.dismiss_consent()
        return await self.scrape_products()

    async def add_to_cart_by_index(self, product_id: str) -> None:
        """Add a product to cart using its data-product-id on the products page."""
        selector = f".productinfo .add-to-cart[data-product-id='{product_id}']"
        try:
            await self.page.wait_for_selector(selector, timeout=5000)
            await self.page.click(selector)
        except Exception:
            # Fallback: click the first add-to-cart that matches
            cards = await self.page.query_selector_all(
                ProductsPageSelectors.PRODUCT_CARD
            )
            for card in cards:
                link = await card.query_selector(
                    ProductsPageSelectors.VIEW_PRODUCT_LINK
                )
                if link:
                    href = await link.get_attribute("href")
                    if href and f"/product_details/{product_id}" in href:
                        btn = await card.query_selector(
                            ProductsPageSelectors.ADD_TO_CART
                        )
                        if btn:
                            await btn.click()
                            break
            else:
                raise

        await self.dismiss_modal()
