import re

from playwright.sync_api import Locator, Page

class HeaderLocators:
    def __init__(self,page: Page) -> None:
        self._page = page
        header = page.get_by_role("banner")

        self.signup_login_link: Locator = header.get_by_role(
            "link",
            name = "Signup / Login",
        )

        self.products_link: Locator = header.get_by_role(
            "link",
            name = "Products",

        )

        self.test_cases_link: Locator = header.get_by_role(
            "link",
            name = "Test Cases",
        )

        self.cart_link: Locator = header.get_by_role(
            "link",
            name = "Cart",
        )
        self.logout_link = (
            page.get_by_role("banner")
            .get_by_role(
            "link",
            name=re.compile(r"Logout$"),
    )
)

    def logged_in_as(
    self,
    user_name: str,
    ) -> Locator:
        return (
         self._page
        .get_by_role("banner")
        .get_by_role("listitem")
        .filter(
            has_text=re.compile(
                rf"Logged in as\s+{re.escape(user_name)}$"
            )
        )
    )

    