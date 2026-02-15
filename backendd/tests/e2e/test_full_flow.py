"""End-to-end test against live AutomationExercise.com site.

Requires internet access and Playwright browsers installed.
Run with: pytest tests/e2e -v
"""

from pathlib import Path

import pytest
import pytest_asyncio
from playwright.async_api import async_playwright

from automation.pages.products_page import ProductsPage
from automation.pages.product_detail_page import ProductDetailPage
from automation.pages.cart_page import CartPage
from automation.pages.signup_page import SignupPage
from automation.pages.checkout_page import CheckoutPage
from automation.pages.payment_page import PaymentPage
from config import settings
from services.filter_engine import filter_products


@pytest_asyncio.fixture
async def browser_context():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        context.set_default_navigation_timeout(settings.TIMEOUT_MS)
        context.set_default_timeout(settings.TIMEOUT_MS)
        yield context
        await context.close()
        await browser.close()


@pytest.mark.asyncio
async def test_search_and_filter(browser_context):
    """Test: navigate to products → search → scrape → verify filtering."""
    page = await browser_context.new_page()

    products_page = ProductsPage(page)

    # Search for 'top'
    await products_page.search_products("top")
    products = await products_page.scrape_products()

    assert len(products) >= 1
    assert any("top" in p.title.lower() for p in products)

    # Filter by price range
    from decimal import Decimal

    filtered = filter_products(products, max_price=Decimal("600"))
    assert all(p.price <= Decimal("600") for p in filtered)


@pytest.mark.asyncio
async def test_scrape_all_products(browser_context):
    """Test: navigate to products page → scrape all → verify count."""
    page = await browser_context.new_page()

    products_page = ProductsPage(page)
    products = await products_page.scrape_all_products()

    # AutomationExercise has 34 products
    assert len(products) >= 20
    assert all(p.price > 0 for p in products)
    assert all(p.id for p in products)


@pytest.mark.asyncio
async def test_full_purchase_flow(browser_context):
    """Test: create account → add to cart → checkout → payment → screenshot."""
    page = await browser_context.new_page()

    # Create account
    signup_page = SignupPage(page)
    email = await signup_page.create_account_and_login()
    assert "@" in email

    # Browse products and add one to cart
    products_page = ProductsPage(page)
    products = await products_page.scrape_all_products()
    assert len(products) >= 1
    target = products[0]

    # Add to cart via product detail
    detail_page = ProductDetailPage(page)
    await detail_page.add_to_cart(target.id)

    # Verify cart
    cart_page = CartPage(page)
    has_items = await cart_page.verify_cart_has_items()
    assert has_items

    # Proceed to checkout
    await cart_page.proceed_to_checkout()

    # Place order
    checkout = CheckoutPage(page)
    await checkout.place_order()

    # Pay
    payment = PaymentPage(page)
    confirmation = await payment.fill_payment_and_submit(
        name_on_card="Test User",
        card_number="4100000000000000",
        cvc="123",
        expiry_month="12",
        expiry_year="2026",
    )
    assert confirmation  # Non-empty confirmation text

    # Screenshot
    Path(settings.SCREENSHOT_DIR).mkdir(exist_ok=True)
    screenshot = await payment.take_confirmation_screenshot("test-e2e")
    assert Path(settings.SCREENSHOT_DIR).joinpath(screenshot).exists()
