"""Pytest lab demonstrating @pytest.fixture, @pytest.mark.parametrize, and pytest.raises (S1-T38)."""

import pytest

from practice_day13.shopping_cart import ShoppingCart


@pytest.fixture
def populated_cart() -> ShoppingCart:
    """Return a ShoppingCart with $100.00 subtotal (2x $30 + 1x $40)."""
    cart = ShoppingCart()
    cart.add_item("Mouse", 30.0, qty=2)
    cart.add_item("Keyboard", 40.0, qty=1)
    return cart


def test_cart_initial_total(populated_cart: ShoppingCart) -> None:
    assert populated_cart.total() == 100.0


@pytest.mark.parametrize(
    "discount_pct, expected_total",
    [
        (0, 100.0),
        (10, 90.0),
        (50, 50.0),
        (100, 0.0),
    ],
)
def test_apply_valid_discounts(
    populated_cart: ShoppingCart,
    discount_pct: float,
    expected_total: float,
) -> None:
    populated_cart.apply_discount(discount_pct)
    assert populated_cart.total() == expected_total


@pytest.mark.parametrize("bad_pct", [-10, -0.1, 100.1, 120])
def test_apply_invalid_discount_raises(
    populated_cart: ShoppingCart,
    bad_pct: float,
) -> None:
    with pytest.raises(ValueError, match="between 0 and 100"):
        populated_cart.apply_discount(bad_pct)


def test_add_negative_price_raises() -> None:
    cart = ShoppingCart()
    with pytest.raises(ValueError, match="negative"):
        cart.add_item("Cable", -5.0, qty=1)
