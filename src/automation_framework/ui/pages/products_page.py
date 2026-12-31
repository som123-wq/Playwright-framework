from playwright.sync_api import Page,Locator
from automation_framework.ui.locators.product_page_locators import ProductPageLocators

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

    @property
    def heading(self) -> Locator:
        return self._locators.heading

    @property
    def searched_products_heading(self) -> Locator:
        return self._locators.searched_products_heading

    
    