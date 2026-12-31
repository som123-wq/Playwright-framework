from playwright.sync_api import Locator, Page


class HomePageLocators:
    def __init__(self, page: Page):
      self.features_items_heading: Locator = page.get_by_role(
            "heading",
            name="Features Items",
            exact=True,
        )

       

        