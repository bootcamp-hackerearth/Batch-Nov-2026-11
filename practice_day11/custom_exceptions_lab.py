"""Guided lab: Custom exceptions InvalidAmountError and InsufficientBalanceError (S1-T32)."""


class InvalidAmountError(Exception):
    """Raised when a payment amount is zero or negative."""


class InsufficientBalanceError(Exception):
    """Raised when a payment exceeds the available wallet balance."""


def process_payment(balance: float, amount: float) -> float:
    """Deduct amount from balance or raise a domain-specific exception."""
    if amount <= 0:
        raise InvalidAmountError(f"Payment amount must be positive, got {amount}.")
    if amount > balance:
        raise InsufficientBalanceError(
            f"Cannot pay ${amount:.2f} from balance ${balance:.2f}."
        )
    return round(balance - amount, 2)


if __name__ == "__main__":
    remaining = process_payment(120.0, 45.5)
    assert remaining == 74.5

    try:
        process_payment(100.0, -10.0)
        raise AssertionError("Expected InvalidAmountError")
    except InvalidAmountError as exc:
        assert "positive" in str(exc)

    try:
        process_payment(50.0, 75.0)
        raise AssertionError("Expected InsufficientBalanceError")
    except InsufficientBalanceError as exc:
        assert "Cannot pay" in str(exc)

    print("All custom exception checks passed! Remaining balance:", remaining)
