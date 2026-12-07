"""Guided lab: ShoppingCart class for pytest fixture, parametrize, and raises practice (S1-T38)."""


class ShoppingCart:
    """Simple shopping cart supporting item additions, percentage discounts, and totals."""

    def __init__(self) -> None:
        self.items: list[dict[str, float | int | str]] = []
        self.discount_pct: float = 0.0

    def add_item(self, name: str, price: float, qty: int = 1) -> None:
        """Add an item to the cart; raise ValueError on invalid name, price, or qty."""
        cleaned = name.strip()
        if not cleaned:
            raise ValueError("Item name cannot be empty.")
        if price < 0:
            raise ValueError(f"Price cannot be negative, got {price}.")
        if qty <= 0:
            raise ValueError(f"Quantity must be positive, got {qty}.")
        self.items.append({"name": cleaned, "price": float(price), "qty": int(qty)})

    def apply_discount(self, pct: float) -> None:
        """Apply a percentage discount in [0, 100]; raise ValueError otherwise."""
        if pct < 0 or pct > 100:
            raise ValueError(f"Discount percentage must be between 0 and 100, got {pct}.")
        self.discount_pct = float(pct)

    def total(self) -> float:
        """Return the discounted cart total rounded to 2 decimal places."""
        subtotal = sum(float(item["price"]) * int(item["qty"]) for item in self.items)
        return round(subtotal * (1.0 - self.discount_pct / 100.0), 2)
