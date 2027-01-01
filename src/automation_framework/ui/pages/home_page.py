from playwright.sync_api import Locator, Page
from automation_framework.ui.locators.home_page_locators import (HomePageLocators,)
from automation_framework.ui.pages.test_cases_page import (TestCasesPage,)
from automation_framework.ui.pages.products_page import (ProductPage,)
from automation_framework.ui.components.header_component import (HeaderComponents, )
from automation_framework.ui.pages.signup_login_page import (
    SignupLoginPage,
)

class HomePage:
    PATH = "/"

    def __init__(self, page: Page) -> None:
        self._page = page
        self._locators = HomePageLocators(page)
        self.header = HeaderComponents(page)

    def open(self) -> None:
        self._page.goto(
            self.PATH,
            wait_until="domcontentloaded",
          
    )


    def open_products(self) -> ProductPage:
        self.header.click_products()
        self._page.wait_for_url("**/products")
        products_page = ProductPage(self._page)
        products_page.dismiss_overlays()
        return products_page

    # @property
    # def signup_login_link(self) -> Locator:
    #     return self._locators.signup_login_link

    # def open_signup_login(self) -> SignupLoginPage:
    #     self.signup_login_link.click()

    #     return SignupLoginPage(self._page)

    def open_test_cases(self) -> TestCasesPage:
        self.header.click_test_cases()
        return TestCasesPage(self._page)

    @property
    def features_items_heading(self) -> Locator:
        return self._locators.features_items_heading



              