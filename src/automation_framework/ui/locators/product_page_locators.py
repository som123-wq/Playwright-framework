from playwright.sync_api import Locator, Page


class ProductPageLocators:
    def __init__(self, page: Page) -> None:
        self._page = page

        self.heading: Locator = page.get_by_role(
            "heading",
            name="All Products",
            exact=True,
        )

        self.listing_heading: Locator = page.locator(".features_items h2.title")

        self.search_input: Locator = page.get_by_placeholder(
            "Search Product"
        )

        self.search_button: Locator = page.locator("#submit_search")

        self.searched_products_heading: Locator = page.get_by_role(
            "heading",
            name="Searched Products",
            exact=True,
        )

        self.category_heading: Locator = page.get_by_role(
            "heading",
            name="Category",
            exact=True,
        )

        self.brands_heading: Locator = page.get_by_role(
            "heading",
            name="Brands",
            exact=True,
        )

        self.category_panel: Locator = page.locator("#accordian")
        self.brands_panel: Locator = page.locator(".brands_products")

        self.product_cards: Locator = page.locator(
            ".features_items .product-image-wrapper"
        )
        self.listing_quantity_inputs: Locator = page.locator(
            ".features_items input"
        )

        self.product_names: Locator = page.locator(
            ".features_items .productinfo p"
        )

        self.product_prices: Locator = page.locator(
            ".features_items .productinfo h2"
        )

        self.view_product_links: Locator = page.locator(
            ".features_items a[href^='/product_details/']"
        )

        self.page_links: Locator = page.locator("a[href]")

        self.cart_modal: Locator = page.locator("#cartModal")
        self.cart_modal_added_heading: Locator = page.locator(
            "#cartModal"
        ).get_by_role("heading", name="Added!")
        self.cart_modal_message: Locator = page.get_by_text(
            "Your product has been added to cart."
        )
        self.view_cart_link: Locator = page.locator(
            "#cartModal a[href='/view_cart']"
        )
        self.continue_shopping_button: Locator = page.get_by_role(
            "button",
            name="Continue Shopping",
        )

        self.subscription_heading: Locator = page.get_by_role(
            "heading",
            name="Subscription",
            exact=True,
        )
        self.subscription_email: Locator = page.locator("#susbscribe_email")
        self.subscription_button: Locator = page.locator("#subscribe")
        self.subscription_success: Locator = page.locator("#success-subscribe")

    def product_name(self, name: str) -> Locator:
        return self._page.get_by_text(
            name,
            exact=True,
        ).first

    def category_section(self, category_name: str) -> Locator:
        return self.category_panel.locator(
            f'a[href="#{category_name}"]'
        )

    def category_subcategory_panel(self, category_name: str) -> Locator:
        return self._page.locator(f"#{category_name}")

    def category_link(self, path: str) -> Locator:
        return self.category_panel.locator(f'a[href="{path}"]')

    def brand_link(self, path: str) -> Locator:
        return self.brands_panel.locator(f'a[href="{path}"]')

    def product_card_by_id(self, product_id: int) -> Locator:
        return self.product_cards.filter(
            has=self._page.locator(
                f".productinfo a.add-to-cart[data-product-id='{product_id}']"
            )
        )
