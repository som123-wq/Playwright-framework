import re

import pytest
from playwright.sync_api import Page, expect

from automation_framework.data.products_catalog import BLUE_TOP, MEN_TSHIRT
from automation_framework.ui.pages.cart_page import CartPage
from automation_framework.ui.pages.home_page import HomePage
from automation_framework.ui.pages.product_details_page import ProductDetailsPage
from automation_framework.ui.pages.products_page import ProductPage


def open_products_page(home_page: HomePage) -> ProductPage:
    home_page.open()
    products_page = home_page.open_products()
    expect(products_page.category_heading).to_be_visible()
    products_page.dismiss_overlays()
    return products_page


def add_listing_product_and_open_cart(
    home_page: HomePage,
    product_id: int,
) -> CartPage:
    products_page = open_products_page(home_page)
    products_page.add_product_to_cart(product_id)
    return products_page.open_cart_from_modal()


def add_details_product_and_open_cart(
    page: Page,
    product_id: int,
    quantity: str,
) -> CartPage:
    details_page = ProductDetailsPage(page)
    details_page.open(product_id)
    details_page.set_quantity(quantity)
    details_page.add_to_cart_and_wait_for_modal()
    return details_page.open_cart_from_modal()


def assert_cart_line(
    cart_page: CartPage,
    product_id: int,
    name: str,
    category: str,
    price: str,
    quantity: str,
    total: str,
) -> None:
    expect(cart_page.product_row(product_id)).to_be_visible()
    assert cart_page.product_name(product_id) == name
    assert cart_page.product_category(product_id) == category
    assert cart_page.product_price(product_id) == price
    assert cart_page.product_quantity(product_id) == quantity
    assert cart_page.product_total(product_id) == total


@pytest.mark.smoke
def test_smk_crt_001_user_can_open_empty_cart_from_header(
    home_page: HomePage,
    page: Page,
) -> None:
    """SMK-CRT-001: shopper can open an empty Cart from the header."""
    home_page.open()
    cart_page = home_page.header.open_cart()

    expect(page).to_have_url(re.compile(r".*/view_cart$"))
    expect(page).to_have_title(CartPage.TITLE)
    assert "Shopping Cart" in cart_page.breadcrumb_text()
    expect(cart_page.empty_cart).to_be_visible()
    expect(cart_page.empty_cart).to_contain_text(
        "Cart is empty! Click here to buy products."
    )
    expect(cart_page.cart_table).to_be_hidden()
    expect(cart_page.proceed_to_checkout_button).to_be_hidden()


@pytest.mark.smoke
def test_smk_crt_002_user_can_open_cart_from_listing_modal(
    home_page: HomePage,
    page: Page,
) -> None:
    """SMK-CRT-002: add from listing and open Cart from the modal, not the header."""
    products_page = open_products_page(home_page)
    products_page.add_product_to_cart(BLUE_TOP.product_id)

    expect(products_page.cart_modal).to_be_visible()
    expect(products_page.cart_modal_added_heading).to_be_visible()
    expect(products_page.cart_modal_message).to_be_visible()
    expect(products_page.view_cart_link).to_be_visible()
    expect(products_page.continue_shopping_button).to_be_visible()

    cart_page = products_page.open_cart_from_modal()

    expect(page).to_have_url(re.compile(r".*/view_cart$"))
    assert_cart_line(
        cart_page,
        BLUE_TOP.product_id,
        BLUE_TOP.name,
        BLUE_TOP.category,
        BLUE_TOP.price,
        "1",
        BLUE_TOP.price,
    )


@pytest.mark.smoke
def test_smk_crt_003_user_can_add_details_quantity_and_open_cart_from_modal(
    page: Page,
) -> None:
    """SMK-CRT-003: details quantity is stored and Cart opens from the modal."""
    cart_page = add_details_product_and_open_cart(
        page,
        BLUE_TOP.product_id,
        "3",
    )

    expect(page).to_have_url(re.compile(r".*/view_cart$"))
    assert cart_page.product_quantity(BLUE_TOP.product_id) == "3"
    assert cart_page.product_total(BLUE_TOP.product_id) == "Rs. 1500"


@pytest.mark.smoke
def test_smk_crt_004_006_user_can_remove_product_and_see_empty_cart(
    home_page: HomePage,
) -> None:
    """SMK-CRT-004 and REG-CRT-006: removing the last product empties Cart."""
    cart_page = add_listing_product_and_open_cart(
        home_page,
        BLUE_TOP.product_id,
    )
    cart_page.remove_product(BLUE_TOP.product_id)

    expect(cart_page.product_row(BLUE_TOP.product_id)).to_have_count(0)
    expect(cart_page.cart_table).to_be_hidden()
    expect(cart_page.empty_cart).to_be_visible()
    expect(cart_page.proceed_to_checkout_button).to_be_hidden()


@pytest.mark.regression
def test_reg_crt_001_cart_page_can_be_opened_directly(page: Page) -> None:
    """REG-CRT-001: Cart is reachable by direct URL."""
    cart_page = CartPage(page)
    cart_page.open()

    expect(page).to_have_url(re.compile(r".*/view_cart$"))
    expect(page).to_have_title(CartPage.TITLE)
    assert "Shopping Cart" in cart_page.breadcrumb_text()


@pytest.mark.regression
def test_reg_crt_002_single_cart_line_shows_product_price_quantity_and_total(
    home_page: HomePage,
) -> None:
    """REG-CRT-002: one cart line shows the selected product accurately."""
    cart_page = add_listing_product_and_open_cart(
        home_page,
        BLUE_TOP.product_id,
    )

    headers = [header.lower() for header in cart_page.table_header_texts()]
    for expected_header in ("item", "description", "price", "quantity", "total"):
        assert expected_header in headers
    assert cart_page.product_ids() == [BLUE_TOP.product_id]
    assert_cart_line(
        cart_page,
        BLUE_TOP.product_id,
        BLUE_TOP.name,
        BLUE_TOP.category,
        BLUE_TOP.price,
        "1",
        BLUE_TOP.price,
    )
    expect(cart_page.proceed_to_checkout_button).to_be_visible()


@pytest.mark.regression
def test_reg_crt_003_two_products_keep_separate_quantities_and_totals(
    home_page: HomePage,
    page: Page,
) -> None:
    """REG-CRT-003: different products stay on separate cart lines."""
    add_details_product_and_open_cart(page, BLUE_TOP.product_id, "5")
    products_page = open_products_page(home_page)
    products_page.add_product_to_cart(MEN_TSHIRT.product_id)
    cart_page = products_page.open_cart_from_modal()

    assert set(cart_page.product_ids()) == {
        BLUE_TOP.product_id,
        MEN_TSHIRT.product_id,
    }
    assert cart_page.product_quantity(BLUE_TOP.product_id) == "5"
    assert cart_page.product_total(BLUE_TOP.product_id) == "Rs. 2500"
    assert cart_page.product_quantity(MEN_TSHIRT.product_id) == "1"
    assert cart_page.product_total(MEN_TSHIRT.product_id) == MEN_TSHIRT.price
    expect(page.get_by_text("Grand Total")).to_have_count(0)


@pytest.mark.regression
def test_reg_crt_004_cart_quantity_is_display_only(
    home_page: HomePage,
) -> None:
    """REG-CRT-004: Cart quantity cannot be edited on the Cart page."""
    cart_page = add_listing_product_and_open_cart(
        home_page,
        BLUE_TOP.product_id,
    )
    quantity_button = cart_page.quantity_button(BLUE_TOP.product_id)

    expect(quantity_button).to_be_visible()
    expect(quantity_button).to_have_class(re.compile(r".*\bdisabled\b.*"))
    expect(cart_page.product_row(BLUE_TOP.product_id).locator("input")).to_have_count(
        0
    )
    cart_page.click_quantity(BLUE_TOP.product_id)

    assert cart_page.product_quantity(BLUE_TOP.product_id) == "1"
    assert cart_page.product_total(BLUE_TOP.product_id) == BLUE_TOP.price


@pytest.mark.regression
def test_reg_crt_005_removing_one_product_keeps_the_other(
    home_page: HomePage,
    page: Page,
) -> None:
    """REG-CRT-005: deleting one line leaves the remaining product unchanged."""
    add_details_product_and_open_cart(page, BLUE_TOP.product_id, "5")
    products_page = open_products_page(home_page)
    products_page.add_product_to_cart(MEN_TSHIRT.product_id)
    cart_page = products_page.open_cart_from_modal()

    cart_page.remove_product(MEN_TSHIRT.product_id)

    expect(cart_page.product_row(MEN_TSHIRT.product_id)).to_have_count(0)
    assert cart_page.product_ids() == [BLUE_TOP.product_id]
    assert cart_page.product_quantity(BLUE_TOP.product_id) == "5"
    assert cart_page.product_total(BLUE_TOP.product_id) == "Rs. 2500"
    expect(cart_page.empty_cart).to_be_hidden()


@pytest.mark.regression
def test_reg_crt_007_empty_cart_here_link_opens_products(
    page: Page,
) -> None:
    """REG-CRT-007: empty Cart here link opens the Products catalog."""
    cart_page = CartPage(page)
    cart_page.open()
    products_page = cart_page.open_products_from_empty_cart()

    expect(page).to_have_url(re.compile(r".*/products$"))
    expect(products_page.heading).to_be_visible()


@pytest.mark.regression
def test_reg_crt_008_009_guest_checkout_requires_login_and_can_return_to_cart(
    home_page: HomePage,
    page: Page,
) -> None:
    """REG-CRT-008 and REG-CRT-009: guest checkout is blocked and Continue On Cart keeps items."""
    cart_page = add_listing_product_and_open_cart(
        home_page,
        BLUE_TOP.product_id,
    )
    cart_page.proceed_to_checkout()

    expect(page).to_have_url(re.compile(r".*/view_cart$"))
    expect(cart_page.checkout_modal).to_be_visible()
    expect(cart_page.checkout_modal_message).to_be_visible()
    expect(cart_page.checkout_register_login_link).to_be_visible()
    expect(cart_page.checkout_register_login_link).to_have_attribute(
        "href",
        "/login",
    )
    expect(cart_page.continue_on_cart_button).to_be_visible()

    cart_page.continue_on_cart()

    expect(cart_page.checkout_modal).to_be_hidden()
    expect(page).to_have_url(re.compile(r".*/view_cart$"))
    assert cart_page.product_quantity(BLUE_TOP.product_id) == "1"


@pytest.mark.regression
def test_reg_crt_010_cart_contents_persist_after_reload(
    page: Page,
) -> None:
    """REG-CRT-010: Cart keeps quantity and total after reload."""
    cart_page = add_details_product_and_open_cart(
        page,
        BLUE_TOP.product_id,
        "5",
    )
    page.reload(wait_until="domcontentloaded")
    cart_page.dismiss_overlays()

    expect(cart_page.product_row(BLUE_TOP.product_id)).to_be_visible()
    assert cart_page.product_quantity(BLUE_TOP.product_id) == "5"
    assert cart_page.product_total(BLUE_TOP.product_id) == "Rs. 2500"


@pytest.mark.regression
def test_reg_crt_011_cart_product_name_opens_product_details(
    home_page: HomePage,
    page: Page,
) -> None:
    """REG-CRT-011: Cart product name opens the matching details page."""
    cart_page = add_listing_product_and_open_cart(
        home_page,
        BLUE_TOP.product_id,
    )
    details_page = cart_page.open_product_details(BLUE_TOP.product_id)

    expect(page).to_have_url(
        re.compile(rf".*/product_details/{BLUE_TOP.product_id}$")
    )
    expect(details_page.name).to_have_text(BLUE_TOP.name)


@pytest.mark.regression
def test_reg_crt_012_trailing_slash_cart_url_is_not_a_cart_page(
    page: Page,
) -> None:
    """REG-CRT-012: trailing-slash Cart URL is not a usable Cart page."""
    response = page.goto("/view_cart/", wait_until="domcontentloaded")

    assert response is not None
    assert response.status == 404
    expect(page).to_have_title(re.compile(r"Page not found at /view_cart/"))
    expect(page.locator("#cart_info_table")).to_have_count(0)


@pytest.mark.regression
def test_reg_crt_013_cart_alias_url_is_not_the_cart_page(
    page: Page,
    home_page: HomePage,
) -> None:
    """REG-CRT-013: /cart is not the Cart page."""
    page.goto("/cart", wait_until="domcontentloaded")

    expect(page).to_have_url(re.compile(r".*/$"))
    expect(home_page.features_items_heading).to_be_visible()
    expect(page.locator("#cart_info_table")).to_have_count(0)
    expect(page.locator(".breadcrumbs")).to_have_count(0)


@pytest.mark.regression
def test_reg_crt_014_listing_add_to_cart_always_uses_quantity_one(
    home_page: HomePage,
) -> None:
    """REG-CRT-014: Products listing has no quantity field and adds quantity 1."""
    products_page = open_products_page(home_page)

    expect(products_page.listing_quantity_inputs).to_have_count(0)
    products_page.add_product_to_cart(MEN_TSHIRT.product_id)
    cart_page = products_page.open_cart_from_modal()

    assert_cart_line(
        cart_page,
        MEN_TSHIRT.product_id,
        MEN_TSHIRT.name,
        MEN_TSHIRT.category,
        MEN_TSHIRT.price,
        "1",
        MEN_TSHIRT.price,
    )


@pytest.mark.regression
def test_reg_crt_015_details_default_and_selected_quantity_are_stored(
    page: Page,
) -> None:
    """REG-CRT-015: details default quantity is 1 and selected quantity is stored."""
    details_page = ProductDetailsPage(page)
    details_page.open(BLUE_TOP.product_id)

    expect(details_page.quantity).to_have_value("1")
    expect(details_page.quantity).to_have_attribute("min", "1")
    expect(details_page.quantity).to_have_attribute("type", "number")

    details_page.set_quantity("3")
    details_page.add_to_cart_and_wait_for_modal()
    cart_page = details_page.open_cart_from_modal()

    assert cart_page.product_quantity(BLUE_TOP.product_id) == "3"
    assert cart_page.product_total(BLUE_TOP.product_id) == "Rs. 1500"


@pytest.mark.regression
def test_reg_crt_016_readding_same_product_increments_quantity(
    page: Page,
) -> None:
    """REG-CRT-016: adding the same product again increases the existing quantity."""
    add_details_product_and_open_cart(page, BLUE_TOP.product_id, "3")
    cart_page = add_details_product_and_open_cart(
        page,
        BLUE_TOP.product_id,
        "2",
    )

    assert cart_page.product_ids() == [BLUE_TOP.product_id]
    assert cart_page.product_quantity(BLUE_TOP.product_id) == "5"
    assert cart_page.product_total(BLUE_TOP.product_id) == "Rs. 2500"


@pytest.mark.regression
def test_reg_crt_017_018_continue_shopping_keeps_item_and_header_opens_cart(
    home_page: HomePage,
    page: Page,
) -> None:
    """REG-CRT-017 and REG-CRT-018: Continue Shopping keeps the item and header Cart opens it."""
    products_page = open_products_page(home_page)
    products_page.add_product_to_cart(MEN_TSHIRT.product_id)
    products_page.continue_shopping()

    expect(products_page.cart_modal).to_be_hidden()
    expect(page).to_have_url(re.compile(r".*/products$"))
    expect(products_page.heading).to_be_visible()

    cart_page = home_page.header.open_cart()

    expect(page).to_have_url(re.compile(r".*/view_cart$"))
    assert cart_page.product_quantity(MEN_TSHIRT.product_id) == "1"
    assert cart_page.product_name(MEN_TSHIRT.product_id) == MEN_TSHIRT.name


@pytest.mark.regression
def test_reg_crt_019_empty_details_quantity_does_not_change_cart(
    page: Page,
) -> None:
    """REG-CRT-019: empty details quantity does not change the cart."""
    add_details_product_and_open_cart(page, BLUE_TOP.product_id, "5")
    details_page = ProductDetailsPage(page)
    details_page.open(BLUE_TOP.product_id)
    details_page.set_quantity("")
    details_page.add_to_cart()

    expect(details_page.cart_modal).to_be_hidden()

    cart_page = CartPage(page)
    cart_page.open()
    assert cart_page.product_quantity(BLUE_TOP.product_id) == "5"
    assert cart_page.product_total(BLUE_TOP.product_id) == "Rs. 2500"


@pytest.mark.regression
def test_reg_crt_020_zero_details_quantity_does_not_change_cart(
    page: Page,
) -> None:
    """REG-CRT-020: quantity 0 is rejected and does not change the cart."""
    add_details_product_and_open_cart(page, BLUE_TOP.product_id, "5")
    details_page = ProductDetailsPage(page)
    details_page.open(BLUE_TOP.product_id)
    details_page.set_quantity("0")
    details_page.add_to_cart()
    expect(details_page.cart_modal).to_be_visible()

    cart_page = CartPage(page)
    cart_page.open()
    assert cart_page.product_quantity(BLUE_TOP.product_id) == "5"
    assert cart_page.product_total(BLUE_TOP.product_id) == "Rs. 2500"


@pytest.mark.regression
def test_reg_crt_021_negative_details_quantity_does_not_reduce_cart(
    page: Page,
) -> None:
    """REG-CRT-021: negative quantity is rejected and does not reduce the cart."""
    add_details_product_and_open_cart(page, BLUE_TOP.product_id, "5")
    details_page = ProductDetailsPage(page)
    details_page.open(BLUE_TOP.product_id)
    details_page.set_quantity("-1")
    details_page.add_to_cart()
    expect(details_page.cart_modal).to_be_visible()

    cart_page = CartPage(page)
    cart_page.open()
    assert cart_page.product_quantity(BLUE_TOP.product_id) == "5"
    assert cart_page.product_total(BLUE_TOP.product_id) == "Rs. 2500"


@pytest.mark.regression
def test_reg_crt_022_reducing_last_unit_does_not_leave_zero_quantity_row(
    page: Page,
) -> None:
    """REG-CRT-022: Cart must not keep a product row with quantity 0."""
    cart_page = add_details_product_and_open_cart(
        page,
        BLUE_TOP.product_id,
        "1",
    )
    expect(cart_page.quantity_button(BLUE_TOP.product_id)).to_have_class(
        re.compile(r".*\bdisabled\b.*")
    )

    details_page = ProductDetailsPage(page)
    details_page.open(BLUE_TOP.product_id)
    details_page.set_quantity("-1")
    details_page.add_to_cart()
    expect(details_page.cart_modal).to_be_visible()

    cart_page.open()
    if cart_page.product_row(BLUE_TOP.product_id).count() == 0:
        expect(cart_page.empty_cart).to_be_visible()
        return

    assert cart_page.product_quantity(BLUE_TOP.product_id) != "0"
    assert cart_page.product_total(BLUE_TOP.product_id) != "Rs. 0"
