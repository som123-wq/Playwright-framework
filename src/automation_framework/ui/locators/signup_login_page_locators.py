from playwright.sync_api import Locator, Page

class SignupLoginPageLocators:
    def __init__(self,page: Page) -> None:
        self.login_heading: Locator = page.get_by_role(
            "heading",
            name="Login to your account",
            exact=True,
        )

        self.signup_form = page.locator("form").filter(
            has=page.get_by_role(
                "button",
                name = "Signup",
                exact=True,
            )
        )

        self.signup_name_input=(
            self.signup_form.get_by_placeholder(
                "Name",
                exact=True,
            )
        )

        self.signup_email_input = (
            self.signup_form.get_by_placeholder(
                "Email Address",
                exact=True,
            )
        )
        self.signup_button = self.signup_form.get_by_role(
            "button",
            name="Signup",
            exact= True,
        )

        self.login_form = page.locator("form").filter(
            has=page.get_by_role(
                "button",
                name="Login",
                exact=True,
            )
        )

        self.login_email_input = (self.login_form.get_by_placeholder(
            "Email Address",
            exact=True,
        ))
        self.login_password_input = (self.login_form.get_by_placeholder(
            "Password",
            exact=True,
        ))
        self.login_button = self.login_form.get_by_role(
            "button",
            name="Login",
            exact=True,
        )

        self.invalid_login_error = self.login_form.get_by_text(
            "Your email or password is incorrect!",
            exact=True,
        )

