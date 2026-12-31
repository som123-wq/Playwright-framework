from playwright.sync_api import Locator, Page
from automation_framework.ui.locators.test_cases_page_locators import (TestCasesPageLocators,)

class TestCasesPage:
    PATH = "/"

    def __init__(self,page: Page) -> None:
        self._page = page
        self._locators = TestCasesPageLocators(page)

    @property
    def heading(self) -> Locator:  
        return self._locators.heading

        
    
