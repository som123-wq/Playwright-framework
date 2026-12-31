from playwright.sync_api import Locator, Page, TimeoutError as PlaywrightTimeoutError

from automation_framework.ui.locators.product_page_locators import ProductPageLocators
from automation_framework.ui.pages.product_details_page import ProductDetailsPage


class ProductPage:
    PATH = "/"

    def __init__(self,page: Page) -> None:
        self._page = page
        self._locators = ProductPageLocators(page)

    def search_for(self,product_name: str) -> None:
        self._locators.search_input.fill(product_name)
        self._locators.search_button.click()

    def product_named(self,product_name: str) -> Locator:
        return self._locators.product_name(product_name)

    def hover_category(self, category_name: str) -> None:
        self.category_section(category_name).hover()

    def expand_category(self, category_name: str) -> None:
        panel = self.category_subcategory_panel(category_name)
        category_section = self.category_section(category_name)
        category_section.scroll_into_view_if_needed()
        if panel.is_visible():
            return

        category_section.click()
        try:
            panel.wait_for(state="visible", timeout=5000)
        except PlaywrightTimeoutError:
            category_section.click()
            panel.wait_for(state="visible")

    def category_section(self, category_name: str) -> Locator:
        return self._locators.category_section(category_name)

    def category_subcategory_panel(self, category_name: str) -> Locator:
        return self._locators.category_subcategory_panel(category_name)

    def category_link(self, path: str) -> Locator:
        return self._locators.category_link(path)

    def open_category_link(
        self,
        category_name: str,
        path: str,
    ) -> None:
        self.expand_category(category_name)
        self.category_link(path).click()

    def category_products_heading_text(self) -> str:
        return " ".join(
            self._locators.category_products_heading.inner_text().split()
        )

    def product_detail_hrefs(self) -> list[str]:
        hrefs = self._locators.view_product_links.evaluate_all(
            "elements => elements.map(element => element.getAttribute('href'))"
        )
        return [href for href in hrefs if href]

    def open_product_details(self, href: str) -> ProductDetailsPage:
        product_link = self._page.locator(
            f".features_items a[href='{href}']"
        ).first
        product_link.scroll_into_view_if_needed()
        product_link.click()
        self._page.wait_for_url(f"**{href}")
        return ProductDetailsPage(self._page)

    def product_names(self) -> list[str]:
        return [
            name.strip()
            for name in self._locators.product_names.all_inner_texts()
        ]

    def open_view_product(self, index: int) -> ProductDetailsPage:
        self._locators.view_product_links.nth(index).click()
        return ProductDetailsPage(self._page)

    @property
    def heading(self) -> Locator:
        return self._locators.heading

    @property
    def searched_products_heading(self) -> Locator:
        return self._locators.searched_products_heading

    @property
    def category_heading(self) -> Locator:
        return self._locators.category_heading

    @property
    def category_products_heading(self) -> Locator:
        return self._locators.category_products_heading

    @property
    def view_product_links(self) -> Locator:
        return self._locators.view_product_links
