from decimal import Decimal

import pytest

from domain.models import Product
from services.filter_engine import filter_products


def _make_product(title: str, price: str) -> Product:
    return Product(
        id=title.lower().replace(" ", "-"),
        title=title,
        price=price,
    )


@pytest.fixture
def sample_products() -> list[Product]:
    return [
        _make_product("Blue Top", "Rs. 500"),
        _make_product("Men Tshirt", "Rs. 400"),
        _make_product("Sleeveless Dress", "Rs. 1000"),
        _make_product("Stylish Dress", "Rs. 1500"),
        _make_product("Winter Top", "Rs. 600"),
        _make_product("Summer White Top", "Rs. 400"),
        _make_product("Fancy Green Top", "Rs. 700"),
        _make_product("Cotton Mull Saree", "Rs. 1500"),
    ]


class TestFilterByQuery:
    def test_substring_match(self, sample_products):
        result = filter_products(sample_products, query="top")
        assert len(result) == 4

    def test_case_insensitive(self, sample_products):
        result = filter_products(sample_products, query="DRESS")
        assert len(result) == 2

    def test_partial_match(self, sample_products):
        result = filter_products(sample_products, query="tshirt")
        assert len(result) == 1
        assert result[0].title == "Men Tshirt"

    def test_no_match(self, sample_products):
        result = filter_products(sample_products, query="nonexistent")
        assert len(result) == 0

    def test_empty_query_returns_all(self, sample_products):
        result = filter_products(sample_products, query="")
        assert len(result) == 8


class TestFilterByPrice:
    def test_max_price_filter(self, sample_products):
        result = filter_products(sample_products, max_price=Decimal("500"))
        assert len(result) == 3
        assert all(p.price <= Decimal("500") for p in result)

    def test_min_price_filter(self, sample_products):
        result = filter_products(sample_products, min_price=Decimal("1000"))
        assert len(result) == 3
        assert all(p.price >= Decimal("1000") for p in result)

    def test_min_and_max_price_filter(self, sample_products):
        result = filter_products(
            sample_products,
            min_price=Decimal("500"),
            max_price=Decimal("1000"),
        )
        assert len(result) == 4
        assert all(
            Decimal("500") <= p.price <= Decimal("1000") for p in result
        )

    def test_max_price_exact_match(self, sample_products):
        result = filter_products(sample_products, max_price=Decimal("400"))
        assert len(result) == 2

    def test_max_price_none_returns_all(self, sample_products):
        result = filter_products(sample_products, max_price=None)
        assert len(result) == 8

    def test_min_price_none_returns_all(self, sample_products):
        result = filter_products(sample_products, min_price=None)
        assert len(result) == 8

    def test_max_price_zero(self, sample_products):
        result = filter_products(sample_products, max_price=Decimal("0"))
        assert len(result) == 0


class TestCombinedFilters:
    def test_query_and_max_price(self, sample_products):
        result = filter_products(
            sample_products, query="top", max_price=Decimal("600")
        )
        assert len(result) == 3
        titles = {p.title for p in result}
        assert "Blue Top" in titles
        assert "Winter Top" in titles
        assert "Summer White Top" in titles

    def test_query_and_min_price(self, sample_products):
        result = filter_products(
            sample_products, query="dress", min_price=Decimal("1200")
        )
        assert len(result) == 1
        assert result[0].title == "Stylish Dress"

    def test_empty_products(self):
        result = filter_products([], query="test")
        assert len(result) == 0
