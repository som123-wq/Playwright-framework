from playwright.sync_api import Locator, Page


class ProductDetailsPageLocators:
    def __init__(self, page: Page) -> None:
        self.product_information: Locator = page.locator(
            ".product-information"
        )
        self.name: Locator = self.product_information.locator("h2").first
        self.category: Locator = self.product_information.locator("p").filter(
            has_text="Category:"
        )
        self.price: Locator = self.product_information.locator("span span")
        self.availability: Locator = self.product_information.locator(
            "p"
        ).filter(has_text="Availability:")
        self.condition: Locator = self.product_information.locator("p").filter(
            has_text="Condition:"
        )
        self.brand: Locator = self.product_information.locator("p").filter(
            has_text="Brand:"
        )
        self.quantity: Locator = page.locator("#quantity")
        self.add_to_cart_button: Locator = page.get_by_role(
            "button",
            name="Add to cart",
        )
