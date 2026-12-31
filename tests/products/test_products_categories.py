import re

import pytest
from playwright.sync_api import Page, expect

from automation_framework.ui.pages.home_page import HomePage


CATEGORY_SECTIONS = ("Women", "Men", "Kids")

CATEGORY_LINKS = (
    pytest.param("Women", "Dress", "/category_products/1", "Women - Dress Products", id="women-dress"),
    pytest.param("Women", "Tops", "/category_products/2", "Women - Tops Products", id="women-tops"),
    pytest.param("Women", "Saree", "/category_products/7", "Women - Saree Products", id="women-saree"),
    pytest.param("Men", "Tshirts", "/category_products/3", "Men - Tshirts Products", id="men-tshirts"),
    pytest.param("Men", "Jeans", "/category_products/6", "Men - Jeans Products", id="men-jeans"),
    pytest.param("Kids", "Dress", "/category_products/4", "Kids - Dress Products", id="kids-dress"),
    pytest.param("Kids", "Tops & Shirts", "/category_products/5", "Kids - Tops & Shirts Products", id="kids-tops-shirts"),
)


def _open_products_page(home_page: HomePage):
    home_page.open()
    return home_page.open_products()


@pytest.mark.regression
def test_category_section_is_visible_and_can_be_hovered(
    home_page: HomePage,
) -> None:
    products_page = _open_products_page(home_page)

    expect(products_page.category_heading).to_be_visible()

    for category_name in CATEGORY_SECTIONS:
        category_section = products_page.category_section(category_name)
        expect(category_section).to_be_visible()
        products_page.hover_category(category_name)
        expect(category_section).to_be_visible()
        products_page.expand_category(category_name)
        expect(
            products_page.category_subcategory_panel(category_name)
        ).to_be_visible()


@pytest.mark.regression
def test_category_links_are_visible_under_each_section(
    home_page: HomePage,
) -> None:
    products_page = _open_products_page(home_page)

    for category_name, subcategory_name, path, _heading in (
        parameter.values for parameter in CATEGORY_LINKS
    ):
        products_page.expand_category(category_name)
        category_link = products_page.category_link(path)
        expect(category_link).to_be_visible()
        expect(category_link).to_contain_text(subcategory_name)


@pytest.mark.regression
@pytest.mark.parametrize(
    ("category_name", "subcategory_name", "path", "heading"),
    CATEGORY_LINKS,
)
def test_category_link_opens_matching_category_products(
    home_page: HomePage,
    page: Page,
    category_name: str,
    subcategory_name: str,
    path: str,
    heading: str,
) -> None:
    products_page = _open_products_page(home_page)
    products_page.open_category_link(category_name, path)

    expect(page).to_have_url(re.compile(rf".*{re.escape(path)}$"))
    heading_text = products_page.category_products_heading_text()
    assert category_name.lower() in heading_text.lower()
    assert "products" in heading_text.lower()
    for token in subcategory_name.replace("&", " ").split():
        assert token.lower() in heading_text.lower()

    product_hrefs = products_page.product_detail_hrefs()
    assert product_hrefs, (
        f"{heading} should list products for {category_name} > {subcategory_name}"
    )

    expected_category = f"Category: {category_name} > {subcategory_name}"
    for href in product_hrefs:
        details_page = products_page.open_product_details(href)
        expect(details_page.category).to_contain_text(expected_category)
        page.go_back()
        expect(page).to_have_url(re.compile(rf".*{re.escape(path)}$"))
