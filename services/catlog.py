PRODUCTS: dict[str, list[str]] = {
    "Sharma Traders": ["Packaged rice", "Cooking oil", "Pulses"],
    "Gupta Stores": ["Tea", "Biscuits", "Soap"],
    "Mehta Wholesale": ["Detergent", "Shampoo", "Toothpaste", "Snacks"],
}


def customers() -> list[str]:
    return list(PRODUCTS)


def products_for(customer: str) -> list[str]:
    return PRODUCTS.get(customer, [])