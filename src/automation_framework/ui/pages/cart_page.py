from playwright.sync_api import Locator, Page

from automation_framework.ui.locators.cart_page_locators import CartPageLocators


def _normalize(text: str) -> str:
    return " ".join(text.replace("\xa0", " ").split())


class CartPage:
    PATH = "/view_cart"

    def __init__(self, page: Page) -> None:
        self._page = page
        self._locators = CartPageLocators(page)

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
            self.product_row(product_id).locator(
                ".cart_quantity button"
            ).inner_text()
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

    @property
    def cart_table(self) -> Locator:
        return self._locators.cart_table

    @property
    def current_url(self) -> str:
        return self._page.url
