from playwright.sync_api import Page, Locator
from automation_framework.data.models.user_data import LoginCredentials, UserData
from automation_framework.ui.locators.signup_login_page_locators import (SignupLoginPageLocators,)
from automation_framework.ui.pages.account_information_page import (AccountInformationPage,)
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from automation_framework.ui.pages.home_page import HomePage

class SignupLoginPage:
    PATH = "/"

    def __init__(self,page: Page)-> None:
        self._page = page
        self._locators = SignupLoginPageLocators(page)

    def open(self) -> None:
        self._page.goto(self.PATH)

    def fill_signup_form(self,user: UserData) -> None:
        self._locators.signup_name_input.fill(user.name)
        self._locators.signup_email_input.fill(user.email)

    def submit_signup(self) -> None:
        self._locators.signup_button.click()    

    def start_signup(self, user: UserData) -> AccountInformationPage: 
        self.fill_signup_form(user)
        self.submit_signup()

        return AccountInformationPage(self._page)

    def fill_login_form(self, credentials: LoginCredentials) -> None:
        self._locators.login_email_input.fill(credentials.email)
        self._locators.login_password_input.fill(credentials.password)

    def submit_login(self) -> None:
        self._locators.login_button.click() 

    def login(self, credentials: LoginCredentials) -> "HomePage":
        self.fill_login_form(credentials)
        self.submit_login()  
        from automation_framework.ui.pages.home_page import HomePage

        return HomePage(self._page)  

       
    @property
    def invalid_login_error(self) -> Locator:
        return self._locators.invalid_login_error   

    @property
    def login_heading(self) -> Locator:
        return self._locators.login_heading