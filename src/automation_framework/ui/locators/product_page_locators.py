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

        self.category_heading: Locator = page.get_by_role(
            "heading",
            name = "Category",
            exact = True,
        )

        self.category_panel: Locator = page.locator("#accordian")

        self.product_names: Locator = page.locator(
            ".features_items .productinfo p"
        )

        self.view_product_links: Locator = page.locator(
            ".features_items a[href^='/product_details/']"
        )

        self.category_products_heading: Locator = page.locator(
            ".features_items h2.title"
        )

        self.page_links: Locator = page.locator("a[href]")

    def product_name(self,name: str) -> Locator:
        return self._page.get_by_text(
            name,
            exact = True,
        ).first

    def category_section(self, category_name: str) -> Locator:
        return self.category_panel.locator(
            f'a[href="#{category_name}"]'
        )

    def category_subcategory_panel(self, category_name: str) -> Locator:
        return self._page.locator(f"#{category_name}")

    def category_link(self, path: str) -> Locator:
        return self.category_panel.locator(f'a[href="{path}"]')
