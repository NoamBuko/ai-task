from decimal import Decimal

import pytest

from domain.models import Product, SearchRequest, PurchaseRequest, CartItem


class TestProductModel:
    def test_price_from_rupee_string(self):
        p = Product(id="1", title="Blue Top", price="Rs. 500")
        assert p.price == Decimal("500")

    def test_price_from_dollar_string(self):
        p = Product(id="1", title="Test", price="$29.99")
        assert p.price == Decimal("29.99")

    def test_price_from_number(self):
        p = Product(id="1", title="Test", price=1500)
        assert p.price == Decimal("1500")

    def test_price_from_decimal(self):
        p = Product(id="1", title="Test", price=Decimal("700"))
        assert p.price == Decimal("700")

    def test_slug_generation(self):
        p = Product(id="1", title="Blue Top", price="Rs. 500")
        assert p.slug == "blue-top"

    def test_slug_special_chars(self):
        p = Product(
            id="1",
            title="Fancy Green Top - Women",
            price="Rs. 700",
        )
        assert p.slug == "fancy-green-top-women"

    def test_default_values(self):
        p = Product(id="1", title="Test", price="Rs. 100")
        assert p.currency == "Rs."
        assert p.source == "automationexercise"
        assert p.description == ""
        assert p.image_url == ""
        assert p.product_url == ""

    def test_product_url_field(self):
        p = Product(
            id="1",
            title="Test",
            price="Rs. 500",
            product_url="https://automationexercise.com/product_details/1",
        )
        assert "product_details/1" in p.product_url


class TestSearchRequest:
    def test_defaults(self):
        req = SearchRequest()
        assert req.query == ""
        assert req.min_price is None
        assert req.max_price is None
        assert req.sort_by == ""

    def test_with_values(self):
        req = SearchRequest(
            query="top",
            min_price=Decimal("100"),
            max_price=Decimal("1000"),
        )
        assert req.query == "top"
        assert req.min_price == Decimal("100")
        assert req.max_price == Decimal("1000")


class TestPurchaseRequest:
    def test_valid_request(self):
        req = PurchaseRequest(
            product_ids=["1", "2"],
            name_on_card="Test User",
            card_number="4100000000000000",
            cvc="123",
            expiry_month="12",
            expiry_year="2026",
        )
        assert req.product_ids == ["1", "2"]
        assert req.name_on_card == "Test User"

    def test_defaults(self):
        req = PurchaseRequest(product_ids=["1"])
        assert req.name_on_card == "Test User"
        assert req.card_number == "4100000000000000"
        assert req.cvc == "123"
        assert req.expiry_month == "12"
        assert req.expiry_year == "2026"


class TestCartItem:
    def test_price_parsing(self):
        item = CartItem(
            id="1",
            title="Blue Top",
            price="Rs. 500",
            quantity=2,
            total="Rs. 1000",
        )
        assert item.price == Decimal("500")
        assert item.total == Decimal("1000")

    def test_default_quantity(self):
        item = CartItem(id="1", title="Test", price="Rs. 100")
        assert item.quantity == 1
        assert item.total == Decimal("0")
