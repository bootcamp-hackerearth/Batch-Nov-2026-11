"""Guided OOP lab: BankAccount class with deposit, withdraw, and history tracking (S1-T26)."""


class BankAccount:
    """Simple bank account with validation and transaction history."""

    def __init__(self, owner: str, balance: float = 0.0) -> None:
        cleaned_owner = owner.strip()
        if not cleaned_owner:
            raise ValueError("Account owner cannot be empty.")
        if balance < 0:
            raise ValueError("Initial balance cannot be negative.")
        self.owner: str = cleaned_owner
        self.balance: float = float(balance)
        self.history: list[str] = [f"OPEN: ${self.balance:.2f}"]

    def deposit(self, amount: float) -> float:
        """Add a positive amount to balance and record in history."""
        if amount <= 0:
            raise ValueError("Deposit amount must be positive.")
        self.balance += amount
        self.history.append(f"DEPOSIT: +${amount:.2f} -> ${self.balance:.2f}")
        return self.balance

    def withdraw(self, amount: float) -> float:
        """Subtract a positive amount from balance; raise ValueError if insufficient funds."""
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive.")
        if amount > self.balance:
            raise ValueError(
                f"Insufficient funds: requested ${amount:.2f}, available ${self.balance:.2f}"
            )
        self.balance -= amount
        self.history.append(f"WITHDRAW: -${amount:.2f} -> ${self.balance:.2f}")
        return self.balance


if __name__ == "__main__":
    acct = BankAccount("Edwin", 100.0)
    assert acct.owner == "Edwin"
    assert acct.balance == 100.0

    assert acct.deposit(50.0) == 150.0
    assert acct.withdraw(40.0) == 110.0
    assert len(acct.history) == 3

    try:
        acct.withdraw(500.0)
        raise AssertionError("Expected ValueError for insufficient funds")
    except ValueError:
        pass

    try:
        acct.deposit(-10.0)
        raise AssertionError("Expected ValueError for negative deposit")
    except ValueError:
        pass

    try:
        acct.withdraw(0.0)
        raise AssertionError("Expected ValueError for zero withdrawal")
    except ValueError:
        pass

    print("All BankAccount assertions passed! Final balance:", acct.balance)
    print("History:", acct.history)
