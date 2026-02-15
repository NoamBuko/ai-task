"""AutomationExercise.com selectors organized by page."""


class ProductsPageSelectors:
    SEARCH_INPUT = "#search_product"
    SEARCH_BUTTON = "#submit_search"
    PRODUCT_CARD = ".product-image-wrapper"
    PRODUCT_NAME = ".productinfo p"
    PRODUCT_PRICE = ".productinfo h2"
    ADD_TO_CART = ".productinfo .add-to-cart"
    VIEW_PRODUCT_LINK = 'a[href*="/product_details/"]'
    OVERLAY_ADD_TO_CART = ".overlay-content .add-to-cart"


class ProductDetailSelectors:
    PRODUCT_NAME = ".product-information h2"
    PRODUCT_PRICE = ".product-information span span"
    ADD_TO_CART = "button.cart"
    QUANTITY_INPUT = "#quantity"
    CATEGORY = ".product-information p"


class CartSelectors:
    CART_TABLE = "#cart_info_table"
    CART_ROW = "#cart_info_table tbody tr"
    ITEM_NAME = "td.cart_description h4 a"
    ITEM_PRICE = "td.cart_price p"
    ITEM_QUANTITY = "td.cart_quantity button"
    ITEM_TOTAL = "td.cart_total p"
    DELETE_BUTTON = "td.cart_delete a.cart_quantity_delete"
    CHECKOUT_BUTTON = ".check_out"
    EMPTY_CART = "#empty_cart"


class CheckoutSelectors:
    PLACE_ORDER_LINK = 'a[href="/payment"]'
    COMMENT_TEXTAREA = "textarea[name='message']"


class PaymentSelectors:
    NAME_ON_CARD = "input[name='name_on_card']"
    CARD_NUMBER = "input[name='card_number']"
    CVC = "input[name='cvc']"
    EXPIRY_MONTH = "input[name='expiry_month']"
    EXPIRY_YEAR = "input[name='expiry_year']"
    SUBMIT_BUTTON = "#submit"
    SUCCESS_MESSAGE = "#success_message"


class SignupSelectors:
    # Signup form (on /login page)
    SIGNUP_NAME = "input[data-qa='signup-name']"
    SIGNUP_EMAIL = "input[data-qa='signup-email']"
    SIGNUP_BUTTON = "button[data-qa='signup-button']"

    # Account info form (on /signup page after initial signup)
    TITLE_MR = "#id_gender1"
    PASSWORD = "#password"
    DAY = "#days"
    MONTH = "#months"
    YEAR = "#years"
    FIRST_NAME = "#first_name"
    LAST_NAME = "#last_name"
    ADDRESS = "#address1"
    COUNTRY = "#country"
    STATE = "#state"
    CITY = "#city"
    ZIPCODE = "#zipcode"
    MOBILE_NUMBER = "#mobile_number"
    CREATE_ACCOUNT_BUTTON = "button[data-qa='create-account']"
    ACCOUNT_CREATED = "h2[data-qa='account-created']"
    CONTINUE_BUTTON = "a[data-qa='continue-button']"

    # Login form
    LOGIN_EMAIL = "input[data-qa='login-email']"
    LOGIN_PASSWORD = "input[data-qa='login-password']"
    LOGIN_BUTTON = "button[data-qa='login-button']"


class CommonSelectors:
    MODAL_CONTINUE = ".modal-footer .btn-success"
    LOGGED_IN_AS = "a:has(i.fa-user)"
    NAVBAR_CART = 'a[href="/view_cart"]'
    NAVBAR_PRODUCTS = 'a[href="/products"]'
    CONSENT_BUTTON = ".fc-cta-consent"
