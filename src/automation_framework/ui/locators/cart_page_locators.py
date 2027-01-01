from playwright.sync_api import Locator, Page


class CartPageLocators:
    def __init__(self, page: Page) -> None:
        self.cart_table: Locator = page.locator("#cart_info_table")
        self.cart_rows: Locator = page.locator("#cart_info_table tbody tr")
        self.table_headers: Locator = page.locator(
            "#cart_info_table thead td, #cart_info_table thead th"
        )
        self.empty_cart: Locator = page.locator("#empty_cart")
        self.empty_cart_products_link: Locator = page.locator(
            "#empty_cart a[href='/products']"
        )
        self.breadcrumb: Locator = page.locator(".breadcrumbs")
        self.proceed_to_checkout: Locator = page.locator("a.check_out")
        self.checkout_modal: Locator = page.locator("#checkoutModal")
        self.checkout_modal_message: Locator = page.get_by_text(
            "Register / Login account to proceed on checkout."
        )
        self.checkout_register_login_link: Locator = page.locator(
            "#checkoutModal a[href='/login']"
        )
        self.continue_on_cart_button: Locator = page.locator(
            ".close-checkout-modal"
        )

    def product_row(self, product_id: int) -> Locator:
        return self.cart_table.locator(f"#product-{product_id}")

    def quantity_button(self, product_id: int) -> Locator:
        return self.product_row(product_id).locator(".cart_quantity button")

    def delete_button(self, product_id: int) -> Locator:
        return self.product_row(product_id).locator(".cart_quantity_delete")

    def product_name_link(self, product_id: int) -> Locator:
        return self.product_row(product_id).locator(".cart_description h4 a")
