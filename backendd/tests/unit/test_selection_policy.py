from decimal import Decimal

import pytest

from domain.exceptions import ProductNotFound
from domain.models import Product
from services.selection_policy import select_cheapest, select_first, select_product


def _make_product(title: str, price: str) -> Product:
    return Product(
        id=title.lower().replace(" ", "-"),
        title=title,
        price=price,
    )


@pytest.fixture
def products() -> list[Product]:
    return [
        _make_product("Blue Top", "Rs. 500"),
        _make_product("Men Tshirt", "Rs. 400"),
        _make_product("Sleeveless Dress", "Rs. 1000"),
    ]


class TestSelectCheapest:
    def test_selects_cheapest(self, products):
        result = select_cheapest(products)
        assert result.title == "Men Tshirt"
        assert result.price == Decimal("400")

    def test_empty_list_raises(self):
        with pytest.raises(ProductNotFound):
            select_cheapest([])

    def test_single_product(self):
        p = _make_product("Single", "Rs. 500")
        assert select_cheapest([p]).title == "Single"


class TestSelectFirst:
    def test_selects_first(self, products):
        result = select_first(products)
        assert result.title == "Blue Top"

    def test_empty_list_raises(self):
        with pytest.raises(ProductNotFound):
            select_first([])


class TestSelectProduct:
    def test_cheapest_policy(self, products):
        result = select_product(products, policy="cheapest")
        assert result.title == "Men Tshirt"

    def test_first_policy(self, products):
        result = select_product(products, policy="first")
        assert result.title == "Blue Top"

    def test_unknown_policy_defaults_to_first(self, products):
        result = select_product(products, policy="unknown")
        assert result.title == "Blue Top"
