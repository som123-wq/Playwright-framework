from playwright.sync_api import Locator, Page


class CartPageLocators:
    def __init__(self, page: Page) -> None:
        self.cart_table: Locator = page.locator("#cart_info_table")
        self.cart_rows: Locator = page.locator("#cart_info_table tbody tr")

    def product_row(self, product_id: int) -> Locator:
        return self.cart_table.locator(f"#product-{product_id}")
