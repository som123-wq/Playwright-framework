from playwright.sync_api import Page

class AccountInformationPageLocators:
    def __init__(self,page: Page) -> None:
        self.heading = page.get_by_role(
            "heading",
            name = "Enter Account Information",
            exact=True,
        )

        self.title_mr = page.locator("#id_gender1")
        self.title_mrs = page.locator("#id_gender2")

        self.password_input = page.locator("#password")
        self.birth_day_dropdown = page.locator("#days")
        self.birth_month_dropdown = page.locator("#months")
        self.birth_year_dropdown = page.locator("#years")

        self.newsletter_checkbox = page.locator("#newsletter")
        self.special_offers_checkbox = page.locator("#optin")

        self.first_name_input = page.locator("#first_name")
        self.last_name_input = page.locator("#last_name")

        self.company_input = page.locator("#company")

        self.address_line_1_input = page.locator("#address1")
        self.address_line_2_input = page.locator("#address2")
        self.country_dropdown = page.locator("#country")
        self.state_input = page.locator("#state")
        self.city_input = page.locator("#city")
       
        
        self.postal_code_input = page.locator("#zipcode")
        self.mobile_number_input = page.locator("#mobile_number")

        self.create_account_button = page.get_by_role(
            "button",
            name = "Create Account",
            exact= True,
        )
