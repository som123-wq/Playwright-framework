from playwright.sync_api import Locator, Page

from automation_framework.ui.locators.account_created_page_locators import AccountCreatedPageLocators

class AccountCreatedPage:
    def __init__(self, page: Page) -> None:
        self._page = page
        self._locators = AccountCreatedPageLocators(page)

    @property
    def heading(self) -> Locator:
        return self._locators.heading
