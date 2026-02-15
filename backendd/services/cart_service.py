from __future__ import annotations

from decimal import Decimal

from domain.models import CartItem
from observability.logger import get_logger

log = get_logger(__name__)

# Module-level in-memory cart store (single-user local dev app)
_cart: dict[str, CartItem] = {}


def add_item(
    product_id: str,
    title: str,
    price: Decimal,
    image_url: str = "",
) -> list[CartItem]:
    """Add or increment item. Returns full cart."""
    if product_id in _cart:
        existing = _cart[product_id]
        new_qty = existing.quantity + 1
        _cart[product_id] = existing.model_copy(
            update={"quantity": new_qty, "total": existing.price * new_qty}
        )
    else:
        _cart[product_id] = CartItem(
            id=product_id,
            title=title,
            price=price,
            quantity=1,
            total=price,
            image_url=image_url,
        )
    log.info("cart_item_added", product_id=product_id, title=title)
    return list(_cart.values())


def remove_item(product_id: str) -> list[CartItem]:
    """Remove item. Returns full cart."""
    _cart.pop(product_id, None)
    log.info("cart_item_removed", product_id=product_id)
    return list(_cart.values())


def get_items() -> list[CartItem]:
    """Return all items."""
    return list(_cart.values())


def clear() -> None:
    """Empty the cart."""
    _cart.clear()
    log.info("cart_cleared")
