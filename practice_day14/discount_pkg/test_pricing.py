"""Unit tests for practice_day14.discount_pkg.pricing (S1-T41)."""

import pytest

from practice_day14.discount_pkg import apply_loyalty_discount


@pytest.mark.parametrize(
    "amount, tier, expected",
    [
        (100.0, "Silver", 95.0),
        (100.0, "gold", 90.0),
        (200.0, "PLATINUM", 170.0),
        (0.0, "gold", 0.0),
    ],
)
def test_apply_loyalty_discount_valid(amount: float, tier: str, expected: float) -> None:
    assert apply_loyalty_discount(amount, tier) == expected


def test_apply_loyalty_discount_invalid_inputs() -> None:
    with pytest.raises(ValueError, match="negative"):
        apply_loyalty_discount(-10.0, "gold")

    with pytest.raises(ValueError, match="Unsupported loyalty tier"):
        apply_loyalty_discount(100.0, "bronze")
