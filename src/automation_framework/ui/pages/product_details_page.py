from playwright.sync_api import Locator, Page

from automation_framework.ui.locators.product_details_page_locators import (
    ProductDetailsPageLocators,
)


def _normalize(text: str) -> str:
    return " ".join(text.replace("\xa0", " ").split())


class ProductDetailsPage:
    def __init__(self, page: Page) -> None:
        self._page = page
        self._locators = ProductDetailsPageLocators(page)

    def name_text(self) -> str:
        return _normalize(self._locators.name.inner_text())

    def category_text(self) -> str:
        return _normalize(self._locators.category.inner_text())

    def price_text(self) -> str:
        return _normalize(self._locators.price.inner_text())

    def availability_text(self) -> str:
        return _normalize(self._locators.availability.inner_text())

    def condition_text(self) -> str:
        return _normalize(self._locators.condition.inner_text())

    def brand_text(self) -> str:
        return _normalize(self._locators.brand.inner_text())

    @property
    def name(self) -> Locator:
        return self._locators.name

    @property
    def category(self) -> Locator:
        return self._locators.category

    @property
    def price(self) -> Locator:
        return self._locators.price

    @property
    def availability(self) -> Locator:
        return self._locators.availability

    @property
    def condition(self) -> Locator:
        return self._locators.condition

    @property
    def brand(self) -> Locator:
        return self._locators.brand

    @property
    def quantity(self) -> Locator:
        return self._locators.quantity

    @property
    def add_to_cart_button(self) -> Locator:
        return self._locators.add_to_cart_button

    @property
    def current_url(self) -> str:
        return self._page.url
