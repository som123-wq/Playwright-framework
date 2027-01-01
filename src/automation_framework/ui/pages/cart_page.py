from playwright.sync_api import Locator, Page

from automation_framework.ui.locators.cart_page_locators import CartPageLocators


def _normalize(text: str) -> str:
    return " ".join(text.replace("\xa0", " ").split())


class CartPage:
    PATH = "/view_cart"
    TITLE = "Automation Exercise - Checkout"

    def __init__(self, page: Page) -> None:
        self._page = page
        self._locators = CartPageLocators(page)

    def open(self) -> None:
        self._page.goto(self.PATH, wait_until="domcontentloaded")
        self.dismiss_overlays()

    def dismiss_overlays(self) -> None:
        self._hide_ad_overlays()

    def product_row(self, product_id: int) -> Locator:
        return self._locators.product_row(product_id)

    def product_name(self, product_id: int) -> str:
        return _normalize(
            self.product_row(product_id).locator(
                ".cart_description h4"
            ).inner_text()
        )

    def product_category(self, product_id: int) -> str:
        return _normalize(
            self.product_row(product_id).locator(
                ".cart_description p"
            ).inner_text()
        )

    def product_price(self, product_id: int) -> str:
        return _normalize(
            self.product_row(product_id).locator(
                ".cart_price p"
            ).inner_text()
        )

    def product_quantity(self, product_id: int) -> str:
        return _normalize(
            self._locators.quantity_button(product_id).inner_text()
        )

    def product_total(self, product_id: int) -> str:
        return _normalize(
            self.product_row(product_id).locator(
                ".cart_total p"
            ).inner_text()
        )

    def product_ids(self) -> list[int]:
        row_ids = self._locators.cart_rows.evaluate_all(
            "rows => rows.map(row => row.id)"
        )
        return [
            int(row_id.replace("product-", ""))
            for row_id in row_ids
            if row_id.startswith("product-")
        ]

    def table_header_texts(self) -> list[str]:
        return [
            _normalize(header)
            for header in self._locators.table_headers.all_inner_texts()
        ]

    def breadcrumb_text(self) -> str:
        return _normalize(self._locators.breadcrumb.inner_text())

    def quantity_button(self, product_id: int) -> Locator:
        return self._locators.quantity_button(product_id)

    def click_quantity(self, product_id: int) -> None:
        self._click(self._locators.quantity_button(product_id))

    def remove_product(self, product_id: int) -> None:
        self._click(self._locators.delete_button(product_id))
        self.product_row(product_id).wait_for(state="detached")

    def open_product_details(self, product_id: int):
        from automation_framework.ui.pages.product_details_page import (
            ProductDetailsPage,
        )

        href = self._locators.product_name_link(product_id).get_attribute("href")
        self._click(self._locators.product_name_link(product_id))
        if href:
            self._page.wait_for_url(f"**{href}")
        details_page = ProductDetailsPage(self._page)
        details_page.dismiss_overlays()
        return details_page

    def open_products_from_empty_cart(self):
        from automation_framework.ui.pages.products_page import ProductPage

        self._click(self._locators.empty_cart_products_link)
        self._page.wait_for_url("**/products")
        products_page = ProductPage(self._page)
        products_page.dismiss_overlays()
        return products_page

    def proceed_to_checkout(self) -> None:
        self._click(self._locators.proceed_to_checkout)
        self._locators.checkout_modal.wait_for(state="visible")

    def continue_on_cart(self) -> None:
        self._click(self._locators.continue_on_cart_button)
        self._locators.checkout_modal.wait_for(state="hidden")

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

    @property
    def cart_table(self) -> Locator:
        return self._locators.cart_table

    @property
    def empty_cart(self) -> Locator:
        return self._locators.empty_cart

    @property
    def proceed_to_checkout_button(self) -> Locator:
        return self._locators.proceed_to_checkout

    @property
    def checkout_modal(self) -> Locator:
        return self._locators.checkout_modal

    @property
    def checkout_modal_message(self) -> Locator:
        return self._locators.checkout_modal_message

    @property
    def checkout_register_login_link(self) -> Locator:
        return self._locators.checkout_register_login_link

    @property
    def continue_on_cart_button(self) -> Locator:
        return self._locators.continue_on_cart_button

    @property
    def current_url(self) -> str:
        return self._page.url

    @property
    def title(self) -> str:
        return self._page.title()
