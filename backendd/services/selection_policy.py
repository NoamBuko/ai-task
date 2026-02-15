from __future__ import annotations

from domain.exceptions import ProductNotFound
from domain.models import Product


def select_cheapest(products: list[Product]) -> Product:
    if not products:
        raise ProductNotFound("No products available for selection")
    return min(products, key=lambda p: p.price)


def select_first(products: list[Product]) -> Product:
    if not products:
        raise ProductNotFound("No products available for selection")
    return products[0]


def select_product(products: list[Product], policy: str = "cheapest") -> Product:
    if policy == "cheapest":
        return select_cheapest(products)
    return select_first(products)
