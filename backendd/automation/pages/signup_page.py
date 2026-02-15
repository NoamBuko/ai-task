from __future__ import annotations

import uuid

from automation.base_page import BasePage
from automation.retry import with_retry
from automation.selectors import SignupSelectors
from config import settings
from domain.exceptions import AccountCreationFailed, LoginFailed
from observability.logger import get_logger

log = get_logger(__name__)


class SignupPage(BasePage):
    @with_retry(max_attempts=3)
    async def create_account_and_login(self) -> str:
        """Create a fresh disposable account via UI and login. Returns the email used."""
        email = f"testuser_{uuid.uuid4().hex[:8]}@testmail.com"
        password = settings.DEFAULT_PASSWORD
        name = f"{settings.DEFAULT_FIRST_NAME} {settings.DEFAULT_LAST_NAME}"

        await self.navigate("/login")
        await self.dismiss_consent()

        # Fill signup form
        await self.page.wait_for_selector(SignupSelectors.SIGNUP_NAME)
        await self.page.fill(SignupSelectors.SIGNUP_NAME, name)
        await self.page.fill(SignupSelectors.SIGNUP_EMAIL, email)
        await self.page.click(SignupSelectors.SIGNUP_BUTTON)

        # Wait for account info form
        try:
            await self.page.wait_for_selector(
                SignupSelectors.PASSWORD, timeout=10000
            )
        except Exception:
            raise AccountCreationFailed(
                "Failed to reach account info form — email may already exist"
            )

        # Fill account details
        await self.page.click(SignupSelectors.TITLE_MR)
        await self.page.fill(SignupSelectors.PASSWORD, password)

        await self.page.select_option(SignupSelectors.DAY, "1")
        await self.page.select_option(SignupSelectors.MONTH, "1")
        await self.page.select_option(SignupSelectors.YEAR, "2000")

        await self.page.fill(
            SignupSelectors.FIRST_NAME, settings.DEFAULT_FIRST_NAME
        )
        await self.page.fill(
            SignupSelectors.LAST_NAME, settings.DEFAULT_LAST_NAME
        )
        await self.page.fill(SignupSelectors.ADDRESS, settings.DEFAULT_ADDRESS)
        await self.page.select_option(
            SignupSelectors.COUNTRY, settings.DEFAULT_COUNTRY
        )
        await self.page.fill(SignupSelectors.STATE, settings.DEFAULT_STATE)
        await self.page.fill(SignupSelectors.CITY, settings.DEFAULT_CITY)
        await self.page.fill(SignupSelectors.ZIPCODE, settings.DEFAULT_ZIPCODE)
        await self.page.fill(
            SignupSelectors.MOBILE_NUMBER, settings.DEFAULT_PHONE
        )

        await self.page.click(SignupSelectors.CREATE_ACCOUNT_BUTTON)

        # Wait for account created confirmation
        try:
            await self.page.wait_for_selector(
                SignupSelectors.ACCOUNT_CREATED, timeout=10000
            )
        except Exception:
            raise AccountCreationFailed("Account creation confirmation not found")

        await self.page.click(SignupSelectors.CONTINUE_BUTTON)
        await self.page.wait_for_load_state("domcontentloaded")

        log.info("account_created", email=email)
        return email

    @with_retry(max_attempts=3)
    async def login(self, email: str, password: str | None = None) -> None:
        """Login with existing credentials."""
        password = password or settings.DEFAULT_PASSWORD

        await self.navigate("/login")
        await self.dismiss_consent()

        await self.page.wait_for_selector(SignupSelectors.LOGIN_EMAIL)
        await self.page.fill(SignupSelectors.LOGIN_EMAIL, email)
        await self.page.fill(SignupSelectors.LOGIN_PASSWORD, password)
        await self.page.click(SignupSelectors.LOGIN_BUTTON)

        try:
            await self.page.wait_for_selector(
                "a:has-text('Logged in as')", timeout=10000
            )
        except Exception:
            raise LoginFailed("Login failed — check credentials")
