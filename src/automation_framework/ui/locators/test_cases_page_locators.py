from playwright.sync_api import Locator, Page

class TestCasesPageLocators:
    def __init__(self, page: Page) -> None:

       self.heading: Locator = page.get_by_role(
            "heading",
            name="Test Cases",
            exact=True,
        )
    

