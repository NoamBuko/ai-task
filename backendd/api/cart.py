from __future__ import annotations

from decimal import Decimal

from fastapi import APIRouter
from pydantic import BaseModel

from domain.models import CartItem
from services import cart_service

router = APIRouter(prefix="/api/cart", tags=["cart"])


class AddToCartBody(BaseModel):
    product_id: str
    title: str
    price: Decimal
    image_url: str = ""


class CartListResponse(BaseModel):
    items: list[CartItem]


@router.post("", response_model=CartListResponse)
def add_to_cart(body: AddToCartBody) -> CartListResponse:
    items = cart_service.add_item(
        product_id=body.product_id,
        title=body.title,
        price=body.price,
        image_url=body.image_url,
    )
    return CartListResponse(items=items)


@router.get("", response_model=CartListResponse)
def get_cart() -> CartListResponse:
    return CartListResponse(items=cart_service.get_items())


@router.delete("/{product_id}", response_model=CartListResponse)
def remove_from_cart(product_id: str) -> CartListResponse:
    items = cart_service.remove_item(product_id)
    return CartListResponse(items=items)


@router.delete("", response_model=CartListResponse)
def clear_cart() -> CartListResponse:
    cart_service.clear()
    return CartListResponse(items=[])
