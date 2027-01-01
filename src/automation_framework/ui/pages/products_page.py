from urllib.parse import quote, urljoin, urlparse, urlsplit, urlunsplit

from playwright.sync_api import Locator, Page, TimeoutError as PlaywrightTimeoutError

from automation_framework.ui.locators.product_page_locators import ProductPageLocators
from automation_framework.ui.pages.cart_page import CartPage
from automation_framework.ui.pages.product_details_page import ProductDetailsPage


def normalize_text(text: str) -> str:
    return " ".join(text.replace("\xa0", " ").split())


class ProductPage:
    PATH = "/products"
    TITLE = "Automation Exercise - All Products"

    def __init__(self, page: Page) -> None:
        self._page = page
        self._locators = ProductPageLocators(page)

    def open(self) -> None:
        self._page.goto(self.PATH, wait_until="domcontentloaded")
        self.dismiss_overlays()

    def dismiss_overlays(self) -> None:
        self._hide_ad_overlays()

    def search_for(self, product_name: str) -> None:
        self._hide_ad_overlays()
        self._locators.search_input.fill(product_name)
        self._click(self._locators.search_button)
        self._hide_ad_overlays()

    def product_named(self, product_name: str) -> Locator:
        return self._locators.product_name(product_name)

    def product_names(self) -> list[str]:
        return [
            normalize_text(name)
            for name in self._locators.product_names.all_inner_texts()
        ]

    def product_prices(self) -> list[str]:
        return [
            normalize_text(price)
            for price in self._locators.product_prices.all_inner_texts()
        ]

    def listing_heading_text(self) -> str:
        return normalize_text(self._locators.listing_heading.inner_text())

    def product_detail_hrefs(self) -> list[str]:
        hrefs = self._locators.view_product_links.evaluate_all(
            "elements => elements.map(element => element.getAttribute('href'))"
        )
        return [href for href in hrefs if href]

    def hover_category(self, category_name: str) -> None:
        self.category_section(category_name).hover()

    def expand_category(self, category_name: str) -> None:
        panel = self.category_subcategory_panel(category_name)
        category_section = self.category_section(category_name)
        category_section.scroll_into_view_if_needed()
        if panel.is_visible():
            return

        self._click(category_section)
        try:
            panel.wait_for(state="visible", timeout=5000)
        except PlaywrightTimeoutError:
            self._click(category_section)
            panel.wait_for(state="visible")

    def category_section(self, category_name: str) -> Locator:
        return self._locators.category_section(category_name)

    def category_subcategory_panel(self, category_name: str) -> Locator:
        return self._locators.category_subcategory_panel(category_name)

    def category_link(self, path: str) -> Locator:
        return self._locators.category_link(path)

    def open_category_link(self, category_name: str, path: str) -> None:
        self.expand_category(category_name)
        self._click(self.category_link(path))

    def brand_link(self, path: str) -> Locator:
        return self._locators.brand_link(path)

    def open_brand_link(self, path: str) -> None:
        self._click(self.brand_link(path))

    def brand_labels(self) -> list[str]:
        return [
            normalize_text(label)
            for label in self._locators.brands_panel.locator("a").all_inner_texts()
        ]

    def add_product_to_cart(self, product_id: int) -> None:
        add_to_cart = self._locators.product_card_by_id(product_id).locator(
            ".productinfo a.add-to-cart"
        )
        self._click(add_to_cart)
        self._locators.cart_modal.wait_for(state="visible")

    def continue_shopping(self) -> None:
        self._click(self._locators.continue_shopping_button)
        self._locators.cart_modal.wait_for(state="hidden")

    def open_cart_from_modal(self) -> CartPage:
        self._click(self._locators.view_cart_link)
        self._page.wait_for_url("**/view_cart")
        cart_page = CartPage(self._page)
        cart_page.dismiss_overlays()
        return cart_page

    def open_product_details(self, href: str) -> ProductDetailsPage:
        product_link = self._page.locator(
            f".features_items a[href='{href}']"
        ).first
        self._click(product_link)
        try:
            self._page.wait_for_url(f"**{href}", timeout=10000)
        except PlaywrightTimeoutError:
            self._click(product_link)
            self._page.wait_for_url(f"**{href}")
        return ProductDetailsPage(self._page)

    def open_product_details_url(self, href: str) -> ProductDetailsPage:
        for attempt in range(3):
            self._page.goto(href, wait_until="domcontentloaded")
            self._page.wait_for_url(f"**{href}")
            if not self._is_site_overloaded():
                return ProductDetailsPage(self._page)
            self._page.wait_for_timeout(1500 * (attempt + 1))
        return ProductDetailsPage(self._page)

    def open_first_product_details(self) -> ProductDetailsPage:
        href = self.product_detail_hrefs()[0]
        return self.open_product_details(href)

    def subscribe(self, email: str) -> None:
        self._locators.subscription_email.scroll_into_view_if_needed()
        self._hide_ad_overlays()
        self._locators.subscription_email.fill(email)
        self.submit_subscription()

    def submit_subscription(self) -> None:
        self._click(self._locators.subscription_button)

    def http_links(self) -> list[str]:
        hrefs = self._locators.page_links.evaluate_all(
            "elements => elements.map(element => element.getAttribute('href'))"
        )
        unique_links: list[str] = []
        seen: set[str] = set()

        for href in hrefs:
            if not href or href.startswith(("#", "javascript:", "mailto:")):
                continue

            absolute_url = urljoin(self._page.url, href).split("#")[0]
            parsed_url = urlparse(absolute_url)
            if parsed_url.scheme not in {"http", "https"}:
                continue
            if absolute_url in seen:
                continue

            seen.add(absolute_url)
            unique_links.append(absolute_url)

        return unique_links

    def broken_http_links(self) -> list[str]:
        broken_links: list[str] = []

        for url in self.http_links():
            request_url = _requestable_url(url)
            status = self._request_status(request_url)
            if status is None:
                broken_links.append(f"{url} -> request failed")
                continue
            if status >= 400:
                broken_links.append(f"{url} -> {status}")

        return broken_links

    def _is_site_overloaded(self) -> bool:
        return (
            self._page.get_by_role(
                "heading",
                name="This website is under heavy load (queue full)",
            ).count()
            > 0
        )

    def _click(self, locator: Locator) -> None:
        locator.scroll_into_view_if_needed()
        self._hide_ad_overlays()
        locator.click()

    def _hide_ad_overlays(self) -> None:
        self._page.evaluate(
            """() => {
                const selectors = [
                    'iframe[id^="aswift"]',
                    'iframe[title="Advertisement"]',
                    'ins.adsbygoogle',
                    '.adsbygoogle',
                    '#google_vignette',
                    'div[id^="google_ads"]',
                ];
                document.querySelectorAll(selectors.join(',')).forEach((element) => {
                    element.style.setProperty('display', 'none', 'important');
                    element.style.setProperty('visibility', 'hidden', 'important');
                    element.style.setProperty('pointer-events', 'none', 'important');
                });
            }"""
        )

    def _request_status(self, url: str) -> int | None:
        last_error = False
        for _ in range(2):
            try:
                response = self._page.request.get(url, timeout=20000)
                if response.status < 500:
                    return response.status
                last_error = False
                status = response.status
            except Exception:
                last_error = True
                status = None
        if last_error:
            return None
        return status

    @property
    def heading(self) -> Locator:
        return self._locators.heading

    @property
    def listing_heading(self) -> Locator:
        return self._locators.listing_heading

    @property
    def searched_products_heading(self) -> Locator:
        return self._locators.searched_products_heading

    @property
    def category_heading(self) -> Locator:
        return self._locators.category_heading

    @property
    def brands_heading(self) -> Locator:
        return self._locators.brands_heading

    @property
    def search_input(self) -> Locator:
        return self._locators.search_input

    @property
    def search_button(self) -> Locator:
        return self._locators.search_button

    @property
    def product_cards(self) -> Locator:
        return self._locators.product_cards

    @property
    def listing_quantity_inputs(self) -> Locator:
        return self._locators.listing_quantity_inputs

    @property
    def view_product_links(self) -> Locator:
        return self._locators.view_product_links

    @property
    def cart_modal(self) -> Locator:
        return self._locators.cart_modal

    @property
    def cart_modal_added_heading(self) -> Locator:
        return self._locators.cart_modal_added_heading

    @property
    def cart_modal_message(self) -> Locator:
        return self._locators.cart_modal_message

    @property
    def view_cart_link(self) -> Locator:
        return self._locators.view_cart_link

    @property
    def continue_shopping_button(self) -> Locator:
        return self._locators.continue_shopping_button

    @property
    def subscription_heading(self) -> Locator:
        return self._locators.subscription_heading

    @property
    def subscription_email(self) -> Locator:
        return self._locators.subscription_email

    @property
    def subscription_button(self) -> Locator:
        return self._locators.subscription_button

    @property
    def subscription_success(self) -> Locator:
        return self._locators.subscription_success

    @property
    def current_url(self) -> str:
        return self._page.url

    @property
    def title(self) -> str:
        return self._page.title()


def _requestable_url(url: str) -> str:
    parts = urlsplit(url)
    return urlunsplit(
        (
            parts.scheme,
            parts.netloc,
            quote(parts.path, safe="/"),
            parts.query,
            parts.fragment,
        )
    )
