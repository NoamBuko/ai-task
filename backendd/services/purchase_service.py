from __future__ import annotations

from automation.browser import browser_manager
from automation.pages.cart_page import CartPage
from automation.pages.checkout_page import CheckoutPage
from automation.pages.payment_page import PaymentPage
from automation.pages.product_detail_page import ProductDetailPage
from automation.pages.signup_page import SignupPage
from domain.enums import RunState, StepName
from domain.models import PurchaseResult
from observability.logger import get_logger
from services.run_manager import run_manager

log = get_logger(__name__)


async def execute_purchase(
    run_id: str,
    product_ids: list[str],
    name_on_card: str = "Test User",
    card_number: str = "4100000000000000",
    cvc: str = "123",
    expiry_month: str = "12",
    expiry_year: str = "2026",
) -> PurchaseResult:
    """Execute the full purchase automation:
    create account → add items to cart → checkout → payment → screenshot.
    """
    context = None
    try:
        await run_manager.mark_running(run_id)
        context = await browser_manager.new_context()
        page = await context.new_page()

        # Create account
        signup_page = SignupPage(page, run_manager, run_id)
        await signup_page.run_step(
            StepName.ACCOUNT_CREATE,
            signup_page.create_account_and_login(),
            detail="Creating disposable account",
        )

        # Add each product to cart
        detail_page = ProductDetailPage(page, run_manager, run_id)
        for i, pid in enumerate(product_ids):
            await detail_page.run_step(
                StepName.ADD_TO_CART,
                detail_page.add_to_cart(pid),
                detail=f"Adding product {pid} to cart ({i + 1}/{len(product_ids)})",
            )

        # Go to cart and proceed to checkout
        cart_page = CartPage(page, run_manager, run_id)
        await cart_page.run_step(
            StepName.VIEW_CART,
            cart_page.verify_cart_has_items(),
            detail="Verifying cart contents",
        )

        # Proceed to checkout
        await cart_page.proceed_to_checkout()

        # Checkout page — place order
        checkout = CheckoutPage(page, run_manager, run_id)
        await checkout.run_step(
            StepName.CHECKOUT,
            checkout.place_order(),
            detail="Placing order",
        )

        # Payment page — fill payment details and submit
        payment = PaymentPage(page, run_manager, run_id)
        confirmation = await payment.run_step(
            StepName.PAYMENT,
            payment.fill_payment_and_submit(
                name_on_card=name_on_card,
                card_number=card_number,
                cvc=cvc,
                expiry_month=expiry_month,
                expiry_year=expiry_year,
            ),
            detail="Processing payment",
        )

        # Screenshot
        screenshot_file = await payment.run_step(
            StepName.SCREENSHOT,
            payment.take_confirmation_screenshot(run_id),
            detail="Taking confirmation screenshot",
        )

        result = PurchaseResult(
            run_id=run_id,
            state=RunState.SUCCESS,
            product_count=len(product_ids),
            screenshot_url=f"/api/screenshots/{screenshot_file}",
            confirmation_text=confirmation,
        )
        await run_manager.complete_run(run_id, result=result)
        return result

    except Exception as e:
        log.error("purchase_failed", run_id=run_id, error=str(e))
        error_result = PurchaseResult(
            run_id=run_id,
            state=RunState.FAILED,
            error=str(e),
        )
        await run_manager.complete_run(run_id, result=error_result, error=str(e))
        return error_result
    finally:
        if context:
            await context.close()
