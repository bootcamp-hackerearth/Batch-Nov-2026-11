def print_multiplication_table(size: int = 5) -> None:
    print(f"--- {size}x{size} Multiplication Table ---")
    for row in range(1, size + 1):
        line = " ".join(f"{row * col:>3}" for col in range(1, size + 1))
        print(line)


def print_price_table(items: list[tuple[str, float, int]]) -> None:
    print("\n--- Retail Price Table ---")
    print(f"{'Item':<18} {'Unit Price':>12} {'Qty':>5} {'Total':>12}")
    print("-" * 50)
    for name, price, qty in items:
        total = price * qty
        print(f"{name:<18} ${price:>11.2f} {qty:>5} ${total:>11.2f}")


if __name__ == "__main__":
    print_multiplication_table(5)
    sample_items = [
        ("Loyalty Voucher", 15.00, 2),
        ("Welcome Bundle", 49.99, 1),
        ("VIP Gift Card", 100.00, 3),
    ]
    print_price_table(sample_items)
