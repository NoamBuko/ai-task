from __future__ import annotations

import re
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any

from pydantic import BaseModel, Field, field_validator

from domain.enums import RunState, StepName


class Product(BaseModel):
    id: str
    title: str
    description: str = ""
    price: Decimal
    currency: str = "Rs."
    image_url: str = ""
    product_url: str = ""
    source: str = "automationexercise"

    @field_validator("price", mode="before")
    @classmethod
    def parse_price(cls, v: Any) -> Decimal:
        if isinstance(v, str):
            cleaned = re.sub(r"[^\d.]", "", v).strip(".")
            return Decimal(cleaned) if cleaned else Decimal("0")
        return Decimal(str(v))

    @property
    def slug(self) -> str:
        return re.sub(r"[^a-z0-9]+", "-", self.title.lower()).strip("-")


class StepTrace(BaseModel):
    step: StepName
    status: str = "started"
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    duration_ms: float | None = None
    detail: str = ""
    error: str | None = None


class SearchRequest(BaseModel):
    query: str = Field(default="", max_length=200)
    min_price: Decimal | None = Field(default=None, ge=0)
    max_price: Decimal | None = Field(default=None, ge=0)
    sort_by: str = Field(default="")


class SearchResult(BaseModel):
    run_id: str
    state: RunState
    products: list[Product] = []
    selected_product_id: str | None = None
    error: str | None = None


class PurchaseRequest(BaseModel):
    product_ids: list[str]
    name_on_card: str = Field(default="Test User", min_length=1, max_length=100)
    card_number: str = Field(default="4100000000000000", min_length=1, max_length=20)
    cvc: str = Field(default="123", min_length=1, max_length=4)
    expiry_month: str = Field(default="12", min_length=1, max_length=2)
    expiry_year: str = Field(default="2026", min_length=4, max_length=4)


class PurchaseResult(BaseModel):
    run_id: str
    state: RunState
    product_count: int = 0
    screenshot_url: str | None = None
    confirmation_text: str | None = None
    error: str | None = None


class CartItem(BaseModel):
    id: str
    title: str
    price: Decimal
    quantity: int = 1
    total: Decimal = Decimal("0")
    currency: str = "Rs."
    image_url: str = ""

    @field_validator("price", "total", mode="before")
    @classmethod
    def parse_price(cls, v: Any) -> Decimal:
        if isinstance(v, str):
            cleaned = re.sub(r"[^\d.]", "", v).strip(".")
            return Decimal(cleaned) if cleaned else Decimal("0")
        return Decimal(str(v))


