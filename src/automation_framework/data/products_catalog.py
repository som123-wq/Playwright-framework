from dataclasses import dataclass


CATALOG_PRODUCT_COUNT = 34


@dataclass(frozen=True)
class CatalogProduct:
    product_id: int
    name: str
    price: str
    category: str
    brand: str


@dataclass(frozen=True)
class CategoryCase:
    parent: str
    child: str
    path: str
    heading: str
    product_count: int


@dataclass(frozen=True)
class BrandCase:
    name: str
    path: str
    product_count: int


BLUE_TOP = CatalogProduct(
    product_id=1,
    name="Blue Top",
    price="Rs. 500",
    category="Women > Tops",
    brand="Polo",
)

MEN_TSHIRT = CatalogProduct(
    product_id=2,
    name="Men Tshirt",
    price="Rs. 400",
    category="Men > Tshirts",
    brand="H&M",
)

CATEGORY_CASES = (
    CategoryCase("Women", "Dress", "/category_products/1", "Women - Dress Products", 3),
    CategoryCase("Women", "Tops", "/category_products/2", "Women - Tops Products", 6),
    CategoryCase("Women", "Saree", "/category_products/7", "Women - Saree Products", 3),
    CategoryCase("Men", "Tshirts", "/category_products/3", "Men - Tshirts Products", 6),
    CategoryCase("Men", "Jeans", "/category_products/6", "Men - Jeans Products", 3),
    CategoryCase("Kids", "Dress", "/category_products/4", "Kids - Dress Products", 6),
    CategoryCase(
        "Kids",
        "Tops & Shirts",
        "/category_products/5",
        "Kids - Tops & Shirts Products",
        7,
    ),
)

BRAND_CASES = (
    BrandCase("Polo", "/brand_products/Polo", 6),
    BrandCase("H&M", "/brand_products/H&M", 5),
    BrandCase("Madame", "/brand_products/Madame", 5),
    BrandCase("Mast & Harbour", "/brand_products/Mast & Harbour", 3),
    BrandCase("Babyhug", "/brand_products/Babyhug", 4),
    BrandCase("Allen Solly Junior", "/brand_products/Allen Solly Junior", 3),
    BrandCase("Kookie Kids", "/brand_products/Kookie Kids", 3),
    BrandCase("Biba", "/brand_products/Biba", 5),
)

CATEGORY_SUBCATEGORIES = {
    "Women": ("Dress", "Tops", "Saree"),
    "Men": ("Tshirts", "Jeans"),
    "Kids": ("Dress", "Tops & Shirts"),
}
