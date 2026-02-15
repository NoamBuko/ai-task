from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    BASE_URL: str = "https://automationexercise.com"
    HEADLESS: bool = True
    TIMEOUT_MS: int = 15000
    SCREENSHOT_DIR: str = "screenshots"
    LOG_LEVEL: str = "INFO"

    # Default account info for disposable accounts
    DEFAULT_PASSWORD: str = "Test@12345"
    DEFAULT_FIRST_NAME: str = "Test"
    DEFAULT_LAST_NAME: str = "User"
    DEFAULT_ADDRESS: str = "123 Test Street"
    DEFAULT_COUNTRY: str = "India"
    DEFAULT_STATE: str = "Maharashtra"
    DEFAULT_CITY: str = "Mumbai"
    DEFAULT_ZIPCODE: str = "400001"
    DEFAULT_PHONE: str = "9876543210"

    model_config = {"env_prefix": "APP_"}


settings = Settings()
