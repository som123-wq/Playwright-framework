from playwright.sync_api import Locator, Page

from automation_framework.ui.locators.product_details_page_locators import (
    ProductDetailsPageLocators,
)


class ProductDetailsPage:
    def __init__(self, page: Page) -> None:
        self._page = page
        self._locators = ProductDetailsPageLocators(page)

    @property
    def category(self) -> Locator:
        return self._locators.category
