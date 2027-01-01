from playwright.sync_api import Locator, Page

from automation_framework.ui.locators.product_details_page_locators import (
    ProductDetailsPageLocators,
)
from automation_framework.ui.pages.cart_page import CartPage


def _normalize(text: str) -> str:
    return " ".join(text.replace("\xa0", " ").split())


class ProductDetailsPage:
    def __init__(self, page: Page) -> None:
        self._page = page
        self._locators = ProductDetailsPageLocators(page)

    def open(self, product_id: int) -> None:
        self._page.goto(
            f"/product_details/{product_id}",
            wait_until="domcontentloaded",
        )
        self.dismiss_overlays()

    def dismiss_overlays(self) -> None:
        self._hide_ad_overlays()

    def set_quantity(self, quantity: str) -> None:
        self._locators.quantity.fill(quantity)

    def add_to_cart(self) -> None:
        self._click(self._locators.add_to_cart_button)

    def add_to_cart_and_wait_for_modal(self) -> None:
        self.add_to_cart()
        self._locators.cart_modal.wait_for(state="visible")

    def open_cart_from_modal(self) -> CartPage:
        self._click(self._locators.view_cart_link)
        self._page.wait_for_url("**/view_cart")
        cart_page = CartPage(self._page)
        cart_page.dismiss_overlays()
        return cart_page

    def continue_shopping(self) -> None:
        self._click(self._locators.continue_shopping_button)
        self._locators.cart_modal.wait_for(state="hidden")

    def _click(self, locator: Locator) -> None:
        locator.scroll_into_view_if_needed()
        self._hide_ad_overlays()
        locator.click()

    def _hide_ad_overlays(self) -> None:
        self._page.evaluate(
            """() => {
                const selectors = [
                    'iframe[id^="aswift"]',
                    'iframe[title="Advertisement"]',
                    'ins.adsbygoogle',
                    '.adsbygoogle',
                    '#google_vignette',
                    'div[id^="google_ads"]',
                ];
                document.querySelectorAll(selectors.join(',')).forEach((element) => {
                    element.style.setProperty('display', 'none', 'important');
                    element.style.setProperty('visibility', 'hidden', 'important');
                    element.style.setProperty('pointer-events', 'none', 'important');
                });
            }"""
        )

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
    def cart_modal(self) -> Locator:
        return self._locators.cart_modal

    @property
    def cart_modal_added_heading(self) -> Locator:
        return self._locators.cart_modal_added_heading

    @property
    def current_url(self) -> str:
        return self._page.url
