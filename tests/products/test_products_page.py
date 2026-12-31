import re

import pytest
from playwright.sync_api import Page, expect

from automation_framework.ui.pages.home_page import HomePage
from automation_framework.ui.pages.products_page import ProductPage


@pytest.mark.smoke
def test_user_can_navigate_from_home_to_products_page(
    home_page: HomePage,
    page: Page,
) -> None:
    home_page.open()
    products_page = home_page.open_products()

    expect(page).to_have_url(re.compile(r".*/products$"))
    expect(page).to_have_title(ProductPage.TITLE)
    expect(products_page.heading).to_be_visible()
    expect(products_page.search_input).to_be_visible()
    expect(products_page.view_product_links.first).to_be_visible()


@pytest.mark.regression
def test_products_page_http_links_are_not_broken(
    home_page: HomePage,
) -> None:
    home_page.open()
    products_page = home_page.open_products()

    expect(products_page.heading).to_be_visible()
    http_links = products_page.http_links()
    assert http_links, "Products page should expose HTTP links"

    broken_links = products_page.broken_http_links()
    assert broken_links == [], (
        "Broken links found on Products page: "
        + ", ".join(broken_links)
    )


@pytest.mark.regression
def test_products_search_box_is_available(
    home_page: HomePage,
) -> None:
    home_page.open()
    products_page = home_page.open_products()

    expect(products_page.search_input).to_be_visible()
    expect(products_page.search_input).to_be_editable()
    expect(products_page.search_input).to_have_attribute(
        "placeholder",
        "Search Product",
    )
    expect(products_page.search_button).to_be_visible()
    expect(products_page.search_button).to_be_enabled()


@pytest.mark.regression
def test_products_search_returns_matching_products(
    home_page: HomePage,
    page: Page,
) -> None:
    search_term = "Blue Top"

    home_page.open()
    products_page = home_page.open_products()
    products_page.search_for(search_term)

    expect(page).to_have_url(re.compile(r".*/products\?search=Blue(\+|%20)Top$"))
    expect(products_page.searched_products_heading).to_be_visible()
    expect(products_page.product_named(search_term)).to_be_visible()

    matched_names = products_page.product_names()
    assert matched_names, "Search should return at least one product"
    assert all(
        search_term.lower() in product_name.lower()
        for product_name in matched_names
    )
