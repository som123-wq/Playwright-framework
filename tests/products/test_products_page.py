import re
from uuid import uuid4

import pytest
from playwright.sync_api import Page, expect

from automation_framework.data.products_catalog import (
    BLUE_TOP,
    BRAND_CASES,
    CATALOG_PRODUCT_COUNT,
    CATEGORY_CASES,
    CATEGORY_SUBCATEGORIES,
    MEN_TSHIRT,
    BrandCase,
    CategoryCase,
)
from automation_framework.ui.pages.home_page import HomePage
from automation_framework.ui.pages.product_details_page import ProductDetailsPage
from automation_framework.ui.pages.products_page import ProductPage


def open_products_page(home_page: HomePage) -> ProductPage:
    home_page.open()
    products_page = home_page.open_products()
    expect(products_page.category_heading).to_be_visible()
    products_page.dismiss_overlays()
    return products_page


def _search_tokens(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", value.lower())


@pytest.mark.smoke
def test_smk_prd_001_user_can_open_products_from_home(
    home_page: HomePage,
    page: Page,
) -> None:
    """SMK-PRD-001: shopper can open a usable Products catalog from Home."""
    home_page.open()
    products_page = home_page.open_products()

    expect(page).to_have_url(re.compile(r".*/products$"))
    expect(page).to_have_title(ProductPage.TITLE)
    expect(products_page.heading).to_be_visible()
    expect(products_page.search_input).to_be_visible()
    expect(products_page.view_product_links.first).to_be_visible()


@pytest.mark.smoke
def test_smk_prd_002_search_returns_known_product(
    home_page: HomePage,
    page: Page,
) -> None:
    """SMK-PRD-002: shopper can find a known product by search."""
    products_page = open_products_page(home_page)
    products_page.search_for(BLUE_TOP.name)

    expect(page).to_have_url(re.compile(r".*/products\?search=Blue(\+|%20)Top$"))
    expect(products_page.searched_products_heading).to_be_visible()
    expect(products_page.product_named(BLUE_TOP.name)).to_be_visible()

    matched_names = products_page.product_names()
    assert matched_names, "Search should return at least one product"
    assert all(
        BLUE_TOP.name.lower() in product_name.lower()
        for product_name in matched_names
    )


@pytest.mark.smoke
def test_smk_prd_003_user_can_open_product_details_from_listing(
    home_page: HomePage,
    page: Page,
) -> None:
    """SMK-PRD-003, REG-PRD-018, REG-PRD-020: details match the listing and Back returns."""
    products_page = open_products_page(home_page)
    details_page = products_page.open_product_details(
        f"/product_details/{BLUE_TOP.product_id}"
    )

    expect(page).to_have_url(
        re.compile(rf".*/product_details/{BLUE_TOP.product_id}$")
    )
    expect(details_page.name).to_have_text(BLUE_TOP.name)
    expect(details_page.price).to_have_text(BLUE_TOP.price)
    expect(details_page.category).to_contain_text(
        f"Category: {BLUE_TOP.category}"
    )
    expect(details_page.availability).to_contain_text("Availability: In Stock")
    expect(details_page.condition).to_contain_text("Condition: New")
    expect(details_page.brand).to_contain_text(f"Brand: {BLUE_TOP.brand}")
    expect(details_page.quantity).to_be_visible()
    expect(details_page.add_to_cart_button).to_be_visible()

    page.go_back()
    expect(page).to_have_url(re.compile(r".*/products$"))
    expect(products_page.heading).to_be_visible()

    second_details = products_page.open_product_details("/product_details/15")
    expect(second_details.name).to_have_text("Printed Off Shoulder Top - White")
    expect(second_details.price).to_have_text("Rs. 315")
    expect(second_details.category).to_contain_text(
        "Category: Kids > Tops & Shirts"
    )
    expect(second_details.brand).to_contain_text("Brand: Babyhug")


@pytest.mark.smoke
def test_smk_prd_004_user_can_add_product_to_cart_from_listing(
    home_page: HomePage,
    page: Page,
) -> None:
    """SMK-PRD-004, REG-PRD-022: add to cart and confirm the cart line."""
    products_page = open_products_page(home_page)
    products_page.add_product_to_cart(BLUE_TOP.product_id)

    expect(products_page.cart_modal).to_be_visible()
    expect(products_page.cart_modal_added_heading).to_be_visible()
    expect(products_page.cart_modal_message).to_be_visible()
    expect(products_page.view_cart_link).to_be_visible()
    expect(products_page.continue_shopping_button).to_be_visible()

    cart_page = products_page.open_cart_from_modal()

    expect(page).to_have_url(re.compile(r".*/view_cart$"))
    expect(cart_page.product_row(BLUE_TOP.product_id)).to_be_visible()
    assert cart_page.product_name(BLUE_TOP.product_id) == BLUE_TOP.name
    assert cart_page.product_category(BLUE_TOP.product_id) == BLUE_TOP.category
    assert cart_page.product_price(BLUE_TOP.product_id) == BLUE_TOP.price
    assert cart_page.product_quantity(BLUE_TOP.product_id) == "1"
    assert cart_page.product_total(BLUE_TOP.product_id) == BLUE_TOP.price


@pytest.mark.smoke
def test_smk_prd_005_women_dress_category_opens_matching_products(
    home_page: HomePage,
    page: Page,
) -> None:
    """SMK-PRD-005: shopper can filter the catalog by Women > Dress."""
    products_page = open_products_page(home_page)
    products_page.open_category_link("Women", "/category_products/1")

    expect(page).to_have_url(re.compile(r".*/category_products/1$"))
    assert products_page.listing_heading_text().lower() == "women - dress products"
    product_names = products_page.product_names()
    assert "Sleeveless Dress" in product_names
    assert "Stylish Dress" in product_names
    assert products_page.product_cards.count() == 3


@pytest.mark.regression
def test_reg_prd_001_products_page_can_be_opened_directly(page: Page) -> None:
    """REG-PRD-001: catalog is reachable by direct URL."""
    products_page = ProductPage(page)
    products_page.open()

    expect(page).to_have_url(re.compile(r".*/products$"))
    expect(page).to_have_title(ProductPage.TITLE)
    expect(products_page.heading).to_be_visible()
    expect(products_page.product_cards).to_have_count(CATALOG_PRODUCT_COUNT)


@pytest.mark.regression
def test_reg_prd_002_003_catalog_cards_and_sidebar_are_usable(
    home_page: HomePage,
) -> None:
    """REG-PRD-002 and REG-PRD-003: every card and sidebar control is usable."""
    products_page = open_products_page(home_page)

    expect(products_page.heading).to_be_visible()
    expect(products_page.product_cards).to_have_count(CATALOG_PRODUCT_COUNT)
    expect(products_page.view_product_links).to_have_count(CATALOG_PRODUCT_COUNT)

    product_names = products_page.product_names()
    product_prices = products_page.product_prices()
    assert len(product_names) == CATALOG_PRODUCT_COUNT
    assert all(product_names), "Every product card should show a name"
    assert len(product_prices) == CATALOG_PRODUCT_COUNT
    assert all(price.startswith("Rs.") for price in product_prices)

    for index in range(CATALOG_PRODUCT_COUNT):
        card = products_page.product_cards.nth(index)
        expect(card.locator(".productinfo a.add-to-cart")).to_be_visible()
        expect(card.locator("a[href^='/product_details/']")).to_be_visible()

    expect(products_page.category_heading).to_be_visible()
    expect(products_page.brands_heading).to_be_visible()
    for category_name in CATEGORY_SUBCATEGORIES:
        expect(products_page.category_section(category_name)).to_be_visible()

    brand_labels = [label.lower() for label in products_page.brand_labels()]
    for brand in BRAND_CASES:
        expect(products_page.brand_link(brand.path)).to_be_visible()
        assert any(
            brand.name.lower() in label and str(brand.product_count) in label
            for label in brand_labels
        ), f"Brand sidebar should show {brand.name} ({brand.product_count})"

    expect(products_page.search_input).to_be_visible()
    expect(products_page.search_input).to_be_editable()
    expect(products_page.search_input).to_have_attribute(
        "placeholder",
        "Search Product",
    )
    expect(products_page.search_button).to_be_visible()
    expect(products_page.search_button).to_be_enabled()
    expect(products_page.subscription_heading).to_be_visible()
    expect(products_page.subscription_email).to_be_visible()


@pytest.mark.regression
def test_reg_prd_004_products_page_http_links_are_not_broken(
    home_page: HomePage,
) -> None:
    """REG-PRD-004: Products page HTTP links resolve."""
    products_page = open_products_page(home_page)

    expect(products_page.heading).to_be_visible()
    http_links = products_page.http_links()
    assert http_links, "Products page should expose HTTP links"

    broken_links = products_page.broken_http_links()
    assert broken_links == [], (
        "Broken links found on Products page: "
        + ", ".join(broken_links)
    )


@pytest.mark.regression
def test_reg_prd_005_invalid_products_url_is_not_a_catalog(page: Page) -> None:
    """REG-PRD-005: trailing-slash Products URL is not a usable catalog."""
    response = page.goto("/products/", wait_until="domcontentloaded")

    assert response is not None
    assert response.status == 404
    expect(page.get_by_role("heading", name="All Products", exact=True)).to_have_count(0)
    expect(page.locator(".features_items .product-image-wrapper")).to_have_count(0)


@pytest.mark.regression
@pytest.mark.parametrize(
    "search_term, expected_name",
    [
        pytest.param("blue top", BLUE_TOP.name, id="REG-PRD-006-lowercase-blue-top"),
        pytest.param("TSHIRT", "Men Tshirt", id="REG-PRD-006-uppercase-tshirt"),
    ],
)
def test_reg_prd_006_search_is_case_insensitive(
    home_page: HomePage,
    search_term: str,
    expected_name: str,
) -> None:
    """REG-PRD-006: search still finds products when letter case changes."""
    products_page = open_products_page(home_page)
    products_page.search_for(search_term)

    expect(products_page.searched_products_heading).to_be_visible()
    matched_names = products_page.product_names()
    assert expected_name in matched_names
    if search_term.lower() == "tshirt":
        assert all(
            "tshirt" in _search_tokens(product_name)
            for product_name in matched_names
        )


@pytest.mark.regression
def test_reg_prd_007_search_matches_name_or_category(
    home_page: HomePage,
    page: Page,
) -> None:
    """REG-PRD-007: partial keywords match product name or category."""
    products_page = open_products_page(home_page)
    products_page.search_for("Top")

    expect(products_page.searched_products_heading).to_be_visible()
    top_names = products_page.product_names()
    assert BLUE_TOP.name in top_names
    assert "Winter Top" in top_names
    assert "Little Girls Mr. Panda Shirt" in top_names

    for href in products_page.product_detail_hrefs():
        details_page = products_page.open_product_details_url(href)
        name = details_page.name_text().lower()
        category = details_page.category_text().lower()
        assert "top" in name or "tops" in category, (
            f"{details_page.name_text()} should match Top by name or category"
        )
        page.go_back()
        expect(page).to_have_url(re.compile(r".*/products\?search=Top$"))

    products_page.search_for("Saree")
    expect(products_page.searched_products_heading).to_be_visible()
    saree_names = products_page.product_names()
    assert len(saree_names) == 3
    assert all("saree" in product_name.lower() for product_name in saree_names)


@pytest.mark.regression
@pytest.mark.parametrize(
    "search_term",
    [
        pytest.param("xyznotaproduct123", id="REG-PRD-008-unknown-term"),
        pytest.param("<script>", id="REG-PRD-011-script-like"),
        pytest.param("%", id="REG-PRD-011-percent"),
    ],
)
def test_reg_prd_008_011_search_rejects_unmatched_or_unsafe_terms(
    home_page: HomePage,
    search_term: str,
) -> None:
    """REG-PRD-008 and REG-PRD-011: unmatched or special input shows no false matches."""
    products_page = open_products_page(home_page)
    products_page.search_for(search_term)

    expect(products_page.searched_products_heading).to_be_visible()
    expect(products_page.search_input).to_be_visible()
    assert products_page.product_names() == []
    expect(products_page.product_cards).to_have_count(0)


@pytest.mark.regression
def test_reg_prd_009_empty_search_keeps_full_catalog(
    home_page: HomePage,
    page: Page,
) -> None:
    """REG-PRD-009: empty search does not hide the catalog."""
    products_page = open_products_page(home_page)
    products_page.search_for("")

    expect(page).to_have_url(re.compile(r".*/products(\?search=)?$"))
    expect(products_page.heading).to_be_visible()
    expect(products_page.product_cards).to_have_count(CATALOG_PRODUCT_COUNT)


@pytest.mark.regression
def test_reg_prd_010_padded_search_still_finds_named_product(
    home_page: HomePage,
) -> None:
    """REG-PRD-010: accidental spaces should still find the named product."""
    products_page = open_products_page(home_page)
    products_page.search_for("  Blue Top  ")

    expect(products_page.product_named(BLUE_TOP.name)).to_be_visible()
    assert BLUE_TOP.name in products_page.product_names()


@pytest.mark.regression
def test_reg_prd_012_second_search_replaces_previous_matches(
    home_page: HomePage,
) -> None:
    """REG-PRD-012: a second search replaces the previous result set."""
    products_page = open_products_page(home_page)
    products_page.search_for(BLUE_TOP.name)
    expect(products_page.product_named(BLUE_TOP.name)).to_be_visible()

    products_page.search_for("Soft Stretch Jeans")
    expect(products_page.searched_products_heading).to_be_visible()
    matched_names = products_page.product_names()
    assert matched_names == ["Soft Stretch Jeans"]
    assert BLUE_TOP.name not in matched_names


@pytest.mark.regression
def test_reg_prd_013_category_panels_expand_to_show_subcategories(
    home_page: HomePage,
) -> None:
    """REG-PRD-013: each parent category expands to reveal its subcategories."""
    products_page = open_products_page(home_page)
    expect(products_page.category_heading).to_be_visible()

    for category_name, subcategory_names in CATEGORY_SUBCATEGORIES.items():
        panel = products_page.category_subcategory_panel(category_name)
        expect(panel).to_be_hidden()
        products_page.hover_category(category_name)
        products_page.expand_category(category_name)
        expect(panel).to_be_visible()
        for subcategory_name in subcategory_names:
            expect(panel.get_by_text(subcategory_name, exact=True)).to_be_visible()


@pytest.mark.regression
@pytest.mark.parametrize(
    "category_case",
    CATEGORY_CASES,
    ids=[
        f"REG-PRD-014-{case.parent}-{case.child}".lower().replace(" ", "-").replace("&", "and")
        for case in CATEGORY_CASES
    ],
)
def test_reg_prd_014_category_link_opens_only_matching_products(
    home_page: HomePage,
    page: Page,
    category_case: CategoryCase,
) -> None:
    """REG-PRD-014: every subcategory lists only products from that category."""
    products_page = open_products_page(home_page)
    products_page.open_category_link(category_case.parent, category_case.path)

    expect(page).to_have_url(
        re.compile(rf".*{re.escape(category_case.path)}$")
    )
    heading_text = products_page.listing_heading_text()
    assert category_case.parent.lower() in heading_text.lower()
    assert "products" in heading_text.lower()
    for token in category_case.child.replace("&", " ").split():
        assert token.lower() in heading_text.lower()

    product_hrefs = products_page.product_detail_hrefs()
    assert len(product_hrefs) == category_case.product_count

    expected_category = (
        f"Category: {category_case.parent} > {category_case.child}"
    )
    for href in product_hrefs:
        details_page = products_page.open_product_details_url(href)
        expect(details_page.category).to_contain_text(expected_category)
        page.go_back()
        expect(page).to_have_url(
            re.compile(rf".*{re.escape(category_case.path)}$")
        )


@pytest.mark.regression
def test_reg_prd_015_unknown_category_does_not_show_valid_assortment(
    page: Page,
) -> None:
    """REG-PRD-015: unknown category id does not present a real assortment."""
    page.goto("/category_products/99", wait_until="domcontentloaded")
    products_page = ProductPage(page)

    assert products_page.product_names() == []
    heading_text = products_page.listing_heading_text().lower()
    assert "women" not in heading_text
    assert "men" not in heading_text
    assert "kids" not in heading_text


@pytest.mark.regression
@pytest.mark.parametrize(
    "brand_case",
    BRAND_CASES,
    ids=[
        f"REG-PRD-016-{brand.name}".lower().replace(" ", "-").replace("&", "and")
        for brand in BRAND_CASES
    ],
)
def test_reg_prd_016_brand_link_opens_matching_brand_products(
    home_page: HomePage,
    page: Page,
    brand_case: BrandCase,
) -> None:
    """REG-PRD-016: each brand lists only that brand and matches the sidebar count."""
    products_page = open_products_page(home_page)
    products_page.open_brand_link(brand_case.path)

    expect(page).to_have_url(re.compile(r".*/brand_products/.+"))
    heading_text = products_page.listing_heading_text()
    assert brand_case.name.lower() in heading_text.lower()
    assert "products" in heading_text.lower()
    assert products_page.product_cards.count() == brand_case.product_count

    product_hrefs = products_page.product_detail_hrefs()
    assert len(product_hrefs) == brand_case.product_count
    for href in product_hrefs:
        details_page = products_page.open_product_details_url(href)
        expect(details_page.brand).to_contain_text(f"Brand: {brand_case.name}")
        page.go_back()
        expect(page).to_have_url(re.compile(r".*/brand_products/.+"))


@pytest.mark.regression
def test_reg_prd_017_unknown_brand_does_not_show_valid_assortment(
    page: Page,
) -> None:
    """REG-PRD-017: unknown brand does not present another brand's products."""
    page.goto("/brand_products/UnknownBrandXYZ", wait_until="domcontentloaded")
    products_page = ProductPage(page)

    assert products_page.product_names() == []
    expect(products_page.product_cards).to_have_count(0)


@pytest.mark.regression
def test_reg_prd_019_unknown_product_is_not_a_real_catalog_item(
    page: Page,
) -> None:
    """REG-PRD-019: unknown product id is not a real purchasable catalog item."""
    page.goto("/product_details/9999", wait_until="domcontentloaded")
    details_page = ProductDetailsPage(page)

    expect(details_page.name).to_have_text("")
    expect(details_page.price).to_have_text("")
    assert details_page.category_text() in {"Category:", "Category:"}
    assert details_page.brand_text() in {"Brand:", "Brand:"}


@pytest.mark.regression
def test_reg_prd_021_continue_shopping_keeps_user_on_products_page(
    home_page: HomePage,
    page: Page,
) -> None:
    """REG-PRD-021: Continue Shopping returns the shopper to the catalog."""
    products_page = open_products_page(home_page)
    products_page.add_product_to_cart(BLUE_TOP.product_id)
    products_page.continue_shopping()

    expect(page).to_have_url(re.compile(r".*/products$"))
    expect(products_page.heading).to_be_visible()

    cart_page = home_page.header.open_cart()
    expect(cart_page.product_row(BLUE_TOP.product_id)).to_be_visible()
    assert cart_page.product_quantity(BLUE_TOP.product_id) == "1"


@pytest.mark.regression
def test_reg_prd_023_024_user_can_add_multiple_and_repeat_products(
    home_page: HomePage,
) -> None:
    """REG-PRD-023 and REG-PRD-024: different products and repeat adds are kept."""
    products_page = open_products_page(home_page)

    products_page.add_product_to_cart(BLUE_TOP.product_id)
    products_page.continue_shopping()
    products_page.add_product_to_cart(MEN_TSHIRT.product_id)
    products_page.continue_shopping()
    products_page.add_product_to_cart(BLUE_TOP.product_id)
    cart_page = products_page.open_cart_from_modal()

    assert set(cart_page.product_ids()) == {
        BLUE_TOP.product_id,
        MEN_TSHIRT.product_id,
    }
    assert cart_page.product_quantity(BLUE_TOP.product_id) == "2"
    assert cart_page.product_quantity(MEN_TSHIRT.product_id) == "1"
    assert cart_page.product_price(MEN_TSHIRT.product_id) == MEN_TSHIRT.price
    assert cart_page.product_category(MEN_TSHIRT.product_id) == MEN_TSHIRT.category


@pytest.mark.regression
def test_reg_prd_025_subscription_accepts_valid_email(
    home_page: HomePage,
) -> None:
    """REG-PRD-025: shopper can subscribe from the Products page."""
    products_page = open_products_page(home_page)
    email = f"qa.products.{uuid4().hex[:10]}@example.com"

    products_page.subscribe(email)

    expect(products_page.subscription_success).to_be_visible()
    expect(products_page.subscription_success).to_contain_text(
        "You have been successfully subscribed!"
    )
    expect(products_page.heading).to_be_visible()


@pytest.mark.regression
def test_reg_prd_026_subscription_rejects_invalid_or_empty_email(
    home_page: HomePage,
) -> None:
    """REG-PRD-026: empty or invalid subscription email is rejected."""
    products_page = open_products_page(home_page)

    products_page.subscription_email.fill("")
    products_page.submit_subscription()
    expect(products_page.subscription_success).to_be_hidden()
    assert products_page.subscription_email.evaluate(
        "element => element.validity.valueMissing"
    )

    products_page.subscription_email.fill("not-an-email")
    products_page.submit_subscription()
    expect(products_page.subscription_success).to_be_hidden()
    assert products_page.subscription_email.evaluate(
        "element => element.validity.typeMismatch || !element.validity.valid"
    )
