import re
import pytest
from playwright.sync_api import expect,Page
from automation_framework.ui.pages.home_page import HomePage
from automation_framework.data.models.user_data import (UserData, AddressData)
from automation_framework.ui.components.header_component import HeaderComponents



@pytest.mark.smoke
def test_application_is_reachable(home_page: HomePage,) -> None:
    home_page.open()
    expect(home_page.features_items_heading).to_be_visible()
    

# @pytest.mark.smoke
# def test_products_page_is_reachable(page: Page)-> None:
#     page.goto("/products")
#     expect(page).to_have_url(re.compile(r".*/products$"))
#     expect(page).to_have_title(re.compile("Automation Exercise"))

@pytest.mark.smoke
def test_user_can_open_test_cases(home_page: HomePage) -> None:
    home_page.open()
    test_cases_page = home_page.open_test_cases()
    expect(test_cases_page.heading).to_be_visible()

@pytest.mark.smoke
def test_user_can_open_products(home_page: HomePage) -> None:
    home_page.open()
    products_page = home_page.open_products()
    expect(products_page.heading).to_be_visible()

@pytest.mark.regression
@pytest.mark.parametrize(
    "product_name",
    [
        pytest.param("Men Tshirt", id="men-tshirt",),
        pytest.param("Blue Top", id="blue-top",),
        pytest.param("Soft Stretch Jeans",id = "soft-stretch-jeans",),
    ],
)
def test_user_can_search_for_product(
    home_page: HomePage,product_name: str) -> None:
    home_page.open()
    products_page = home_page.open_products()
    products_page.search_for(product_name)

    expect(products_page.searched_products_heading).to_be_visible()
    expect(products_page.product_named(product_name)).to_be_visible()

# @pytest.mark.regression
# def test_user_can_search_for_tshirt(home_page: HomePage) -> None:
#     product_name = "Men Tshirt"
#     home_page.open()
#     products_page = home_page.open_products()
#     products_page.search_for(product_name)

#     expect(products_page.searched_products_heading).to_be_visible()
#     expect(products_page.product_named(product_name)).to_be_visible()    

@pytest.mark.regression
def test_user_can_start_signup(
    home_page: HomePage,
    unique_user: UserData,
) -> None:
    home_page.open()

    signup_login_page = home_page.header.open_signup_login()
    account_information_page = signup_login_page.start_signup(unique_user)
    expect(account_information_page.heading).to_be_visible()

@pytest.mark.regression
def test_user_can_enter_account_information(
    home_page: HomePage,
    unique_user: UserData,
) -> None:
    home_page.open()

    signup_login_page = (
        home_page.header.open_signup_login()
    )

    account_information_page = (
        signup_login_page.start_signup(unique_user)
    )

    expect(account_information_page.heading).to_be_visible()

    account_information_page.fill_account_details(
        unique_user
    )

    expect(
        account_information_page.password_input
    ).to_have_value(unique_user.password)

    expect(
        account_information_page.newsletter_checkbox
    ).to_be_checked()

    expect(
        account_information_page.special_offers_checkbox
    ).to_be_checked()    

    account_information_page.fill_address_details(
    unique_user.address
    )
    expect(account_information_page.first_name_input).to_have_value(unique_user.address.first_name)
    expect(account_information_page.country_dropdown).to_have_value(unique_user.address.country)
    expect(account_information_page.city_input).to_have_value(unique_user.address.city)


@pytest.mark.regression
def test_user_can_register_account(
    home_page: HomePage,
    managed_user: UserData,
) -> None:
    home_page.open()

    signup_login_page = home_page.header.open_signup_login()
    account_information_page = signup_login_page.start_signup(managed_user)
    expect(account_information_page.heading).to_be_visible()
    account_information_page.fill_account_details(managed_user)
    account_information_page.fill_address_details(managed_user.address)
    account_created_page = account_information_page.submit_registration()
    expect(account_created_page.heading).to_be_visible()

@pytest.mark.regression
def test_registered_user_can_login(
    home_page: HomePage,
    registered_user: UserData
) -> None:
    home_page.open()
    signup_login_page = (home_page.header.open_signup_login())
    logged_in_home_page = signup_login_page.login(registered_user.credentials)
    expect(logged_in_home_page.header.logged_in_as(registered_user.name)).to_be_visible()

@pytest.mark.regression
def test_unregistered_user_cannot_login(
    home_page: HomePage,
    unique_user: UserData,
) -> None:
   home_page.open()
   signup_login_page = (home_page.header.open_signup_login())
   signup_login_page.fill_login_form(unique_user.credentials)
   signup_login_page.submit_login()
   expect(signup_login_page.invalid_login_error).to_be_visible()

@pytest.mark.regression
def test_registered_user_can_logout(
    home_page: HomePage,
    registered_user: UserData,
) -> None:
    home_page.open()
    signup_login_page = (home_page.header.open_signup_login())
    logged_in_page = signup_login_page.login(registered_user.credentials)
    
    expect(logged_in_page.header.logged_in_as(registered_user.name)).to_be_visible()
    login_page_after_logout = (
        logged_in_page.header.logout()
    )

    expect(
        login_page_after_logout.login_heading
    ).to_be_visible()


