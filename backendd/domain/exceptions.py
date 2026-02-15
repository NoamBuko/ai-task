class AutomationError(Exception):
    """Base exception for automation errors."""


class AccountCreationFailed(AutomationError):
    """Account creation on AutomationExercise failed."""


class LoginFailed(AutomationError):
    """Login to AutomationExercise failed."""


class ProductNotFound(AutomationError):
    """Requested product not found on the page."""


class CheckoutFailed(AutomationError):
    """Checkout process failed."""


class PaymentFailed(AutomationError):
    """Payment submission failed."""


class RunNotFound(Exception):
    """Run ID not found in the run manager."""
