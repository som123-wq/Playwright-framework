from playwright.sync_api import Locator, Page
from automation_framework.ui.locators.header_locators import(HeaderLocators,)
from automation_framework.ui.pages.cart_page import CartPage
from automation_framework.ui.pages.signup_login_page import (SignupLoginPage)

class HeaderComponents:
    def __init__(self,page: Page) -> None:
        self._page = page
        self._locators = HeaderLocators(page)

    def click_products(self) -> None:
        self._locators.products_link.click()

    def click_test_cases(self) -> None:
        self._locators.test_cases_link.click()

    def open_cart(self) -> CartPage:
        self._locators.cart_link.click()
        return CartPage(self._page)

    @property
    def signup_login_link(self) -> Locator:
        return self._locators.signup_login_link   

    def open_signup_login(self) -> SignupLoginPage:
        self._locators.signup_login_link.click()
        return SignupLoginPage(self._page)    

    def logged_in_as(
    self,
    user_name: str,
) -> Locator:
        return self._locators.logged_in_as(user_name)     

    def logout(self) -> SignupLoginPage:
        self._locators.logout_link.click()
        return SignupLoginPage(self._page)