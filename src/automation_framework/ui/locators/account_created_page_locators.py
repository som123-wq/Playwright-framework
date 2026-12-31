from playwright.sync_api import Page


class AccountCreatedPageLocators:
    def __init__(self, page: Page) -> None:
        self.heading = page.get_by_role(
            "heading",
            name="Account Created!",
            exact=True,
        )