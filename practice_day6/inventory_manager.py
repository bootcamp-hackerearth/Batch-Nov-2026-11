"""Dictionary-backed inventory manager supporting add, search, update, and delete."""


def add_item(inventory: dict[str, dict], sku: str, name: str, qty: int, price: float) -> bool:
    """Add a new item to inventory; return False if SKU already exists."""
    key = sku.strip().upper()
    if not key or key in inventory:
        return False
    inventory[key] = {"sku": key, "name": name.strip(), "qty": qty, "price": price}
    return True


def search_item(inventory: dict[str, dict], query: str) -> list[dict]:
    """Search items by exact SKU or case-insensitive substring in item name."""
    term = query.strip().lower()
    return [
        item
        for item in inventory.values()
        if term in item["sku"].lower() or term in item["name"].lower()
    ]


def update_item(
    inventory: dict[str, dict],
    sku: str,
    qty: int | None = None,
    price: float | None = None,
) -> bool:
    """Update quantity and/or price for an existing SKU."""
    key = sku.strip().upper()
    if key not in inventory:
        return False
    if qty is not None:
        inventory[key]["qty"] = qty
    if price is not None:
        inventory[key]["price"] = price
    return True


def delete_item(inventory: dict[str, dict], sku: str) -> bool:
    """Remove an item by SKU; return False if not found."""
    key = sku.strip().upper()
    return inventory.pop(key, None) is not None


if __name__ == "__main__":
    store: dict[str, dict] = {}
    print("Add SKU-01:", add_item(store, "sku-01", "Wireless Mouse", 25, 19.99))
    print("Add SKU-02:", add_item(store, "sku-02", "Mechanical Keyboard", 12, 79.50))
    print("Duplicate SKU-01:", add_item(store, "SKU-01", "Mouse", 5, 10.00))
    print("Search 'mouse':", search_item(store, "mouse"))
    print("Update SKU-02 qty:", update_item(store, "SKU-02", qty=18))
    print("Delete SKU-01:", delete_item(store, "SKU-01"))
    print("Final inventory:", store)
