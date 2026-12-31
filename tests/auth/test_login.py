import pytest
from playwright.sync_api import expect

from automation_framework.data.models.login_case import LoginCase
from automation_framework.ui.pages.home_page import HomePage


@pytest.mark.regression
def test_valid_credentials_can_login(
    home_page: HomePage,
    valid_login_case: LoginCase,
) -> None:
    home_page.open()

    signup_login_page = home_page.header.open_signup_login()
    logged_in_home_page = signup_login_page.login(
        valid_login_case.credentials
    )

    expect(
        logged_in_home_page.header.logged_in_as(valid_login_case.name)
    ).to_be_visible()


@pytest.mark.regression
def test_invalid_credentials_cannot_login(
    home_page: HomePage,
    invalid_login_case: LoginCase,
) -> None:
    home_page.open()

    signup_login_page = home_page.header.open_signup_login()
    signup_login_page.fill_login_form(invalid_login_case.credentials)
    signup_login_page.submit_login()

    expect(signup_login_page.invalid_login_error).to_be_visible()
