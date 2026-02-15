from enum import Enum


class RunState(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"


class StepName(str, Enum):
    ACCOUNT_CREATE = "account_create"
    LOGIN = "login"
    SEARCH_PRODUCTS = "search_products"
    SCRAPE_PRODUCTS = "scrape_products"
    FILTER_PRODUCTS = "filter_products"
    ADD_TO_CART = "add_to_cart"
    VIEW_CART = "view_cart"
    CHECKOUT = "checkout"
    PAYMENT = "payment"
    SCREENSHOT = "screenshot"
