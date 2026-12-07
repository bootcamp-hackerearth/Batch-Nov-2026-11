"""Guided lab: Mini CLI using argparse with graceful ValueError handling (S1-T44)."""

import argparse
import sys


def validate_order(customer: str, spend: float) -> str:
    """Validate customer name and spend amount, returning a formatted summary."""
    cleaned = customer.strip().upper()
    if not cleaned:
        raise ValueError("Customer ID cannot be empty.")
    if spend <= 0:
        raise ValueError(f"Spend must be positive, got {spend}.")
    return f"[OK] Customer={cleaned} | Spend=${spend:,.2f}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Day 15 Mini CLI Lab")
    parser.add_argument("--customer", default="CUST-01", help="Customer identifier")
    parser.add_argument("--spend", type=float, default=125.0, help="Order spend amount")
    parser.add_argument(
        "--invalid",
        action="store_true",
        help="Simulate invalid negative spend to test graceful error handling",
    )
    args = parser.parse_args(argv)

    spend_val = -50.0 if args.invalid else args.spend
    try:
        print(validate_order(args.customer, spend_val))
        return 0
    except ValueError as exc:
        print(f"[VALIDATION ERROR] {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
