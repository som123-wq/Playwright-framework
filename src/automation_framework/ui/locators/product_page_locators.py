from playwright.sync_api import Locator, Page

class ProductPageLocators:
    def __init__(self,page: Page) -> None:
        self._page = page

       
        self.heading: Locator = page.get_by_role(
            "heading",
            name = "All Products",
            exact = True,
        )

        self.search_input: Locator = page.get_by_placeholder(
            "Search Product"
        )

        self.search_button: Locator = page.locator("#submit_search")

        self.searched_products_heading: Locator = page.get_by_role(
            "heading",
            name = "Searched Products",
            exact = True,
        )
    def product_name(self,name: str) -> Locator:
        return self._page.get_by_text(
            name,
            exact = True,
        ).first    

        