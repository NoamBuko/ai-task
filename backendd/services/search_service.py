from __future__ import annotations

from decimal import Decimal

from automation.browser import browser_manager
from automation.pages.products_page import ProductsPage
from domain.enums import StepName
from domain.models import Product
from observability.logger import get_logger
from services.filter_engine import filter_products
from services.run_manager import run_manager
from services.selection_policy import select_product

log = get_logger(__name__)


async def execute_search(
    run_id: str,
    query: str = "",
    min_price: Decimal | None = None,
    max_price: Decimal | None = None,
    sort_by: str = "",
) -> list[Product]:
    """Execute the full search automation: navigate → search → scrape → filter."""
    context = None
    try:
        await run_manager.mark_running(run_id)
        context = await browser_manager.new_context()
        page = await context.new_page()

        products_page = ProductsPage(page, run_manager, run_id)

        # Search on site if query provided, otherwise scrape all
        if query:
            await products_page.run_step(
                StepName.SEARCH_PRODUCTS,
                products_page.search_products(query),
                detail=f"Searching for '{query}'",
            )
        else:
            await products_page.run_step(
                StepName.SEARCH_PRODUCTS,
                products_page.navigate("/products"),
                detail="Loading products page",
            )
            await products_page.dismiss_consent()

        # Scrape products from the page
        products = await products_page.run_step(
            StepName.SCRAPE_PRODUCTS,
            products_page.scrape_products(),
            detail="Scraping product listings",
        )

        # Apply price filters client-side
        filtered = filter_products(
            products, min_price=min_price, max_price=max_price
        )
        await run_manager.emit_step(
            run_id,
            StepName.FILTER_PRODUCTS,
            status="completed",
            detail=f"Found {len(filtered)} of {len(products)} products matching filters",
        )

        # Select recommended product by policy (cheapest by default)
        selected_id: str | None = None
        if filtered:
            selected = select_product(filtered, policy=sort_by or "cheapest")
            selected_id = selected.id
            log.info(
                "product_selected",
                run_id=run_id,
                product_id=selected_id,
                policy=sort_by or "cheapest",
            )

        await run_manager.complete_run(
            run_id, result={"products": filtered, "selected_product_id": selected_id}
        )
        return filtered

    except Exception as e:
        log.error("search_failed", run_id=run_id, error=str(e))
        await run_manager.complete_run(run_id, error=str(e))
        return []
    finally:
        if context:
            await context.close()
