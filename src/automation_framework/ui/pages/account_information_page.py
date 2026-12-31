from playwright.sync_api import Locator, Page
from automation_framework.data.models.user_data import (UserData, AddressData)
from automation_framework.ui.locators.account_information_page_locators import (AccountInformationPageLocators,)
from automation_framework.ui.pages.account_created_page import (AccountCreatedPage,)

class AccountInformationPage:
    def __init__(self,page: Page) -> None:
        self._page = page
        self._locators = AccountInformationPageLocators(page)

    @property
    def heading(self) -> Locator:
        return self._locators.heading 

    @property
    def password_input(self) -> Locator:
        return self._locators.password_input

    @property
    def newsletter_checkbox(self) -> Locator:
        return self._locators.newsletter_checkbox

    @property
    def special_offers_checkbox(self) -> Locator:
        return self._locators.special_offers_checkbox

    def fill_account_details(self,user: UserData) -> None:
        title_options={
            "Mr": self._locators.title_mr,
            "Mrs": self._locators.title_mrs,
        }
        title_option = title_options.get(user.title)

        if title_option is None:
            raise ValueError(f"Unsupported user title: {user.title}")

        title_option.check()

        self._locators.password_input.fill(user.password)

        self._locators.birth_day_dropdown.select_option(value=user.birth_day)
        self._locators.birth_month_dropdown.select_option(value=user.birth_month)
        self._locators.birth_year_dropdown.select_option(value=user.birth_year) 

        self._locators.newsletter_checkbox.set_checked(user.newsletter)
        self._locators.special_offers_checkbox.set_checked(user.special_offers)  

    @property
    def first_name_input(self) -> Locator:
        return self._locators.first_name_input

    @property
    def country_dropdown(self) -> Locator:
        return self._locators.country_dropdown

    @property
    def city_input(self) -> Locator:
        return self._locators.city_input

    def fill_address_details(self,address: AddressData) -> None:
        self._locators.first_name_input.fill(address.first_name)
        self._locators.last_name_input.fill(address.last_name)
        self._locators.company_input.fill(address.company)
        self._locators.address_line_1_input.fill(address.address_line_1)
        self._locators.address_line_2_input.fill(address.address_line_2)
        self._locators.country_dropdown.select_option(value=address.country)
        self._locators.city_input.fill(address.city)
        self._locators.state_input.fill(address.state)
        
        self._locators.postal_code_input.fill(address.postal_code)
        self._locators.mobile_number_input.fill(address.mobile_number)

    def submit_registration(self) -> AccountCreatedPage:
        self._locators.create_account_button.click()
        return AccountCreatedPage(self._page)