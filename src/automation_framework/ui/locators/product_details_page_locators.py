from playwright.sync_api import Locator, Page


class ProductDetailsPageLocators:
    def __init__(self, page: Page) -> None:
        self.product_information: Locator = page.locator(
            ".product-information"
        )
        self.category: Locator = self.product_information.get_by_text(
            "Category:",
        )
