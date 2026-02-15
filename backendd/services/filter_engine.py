from __future__ import annotations

from decimal import Decimal

from domain.models import Product


def filter_products(
    products: list[Product],
    query: str = "",
    min_price: Decimal | None = None,
    max_price: Decimal | None = None,
) -> list[Product]:
    """Filter products by case-insensitive substring match and price range."""
    results = products

    if query:
        query_lower = query.lower()
        results = [p for p in results if query_lower in p.title.lower()]

    if min_price is not None:
        results = [p for p in results if p.price >= min_price]

    if max_price is not None:
        results = [p for p in results if p.price <= max_price]

    return results
