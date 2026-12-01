"""Modular 4-operation calculator with docstrings (W1D5 S1-T14)."""


def add(a: float, b: float) -> float:
    """Return the sum of a and b."""
    return a + b


def subtract(a: float, b: float) -> float:
    """Return the difference a - b."""
    return a - b


def multiply(a: float, b: float) -> float:
    """Return the product of a and b."""
    return a * b


def divide(a: float, b: float) -> float:
    """Return a / b, raising ZeroDivisionError when b is 0."""
    if b == 0:
        raise ZeroDivisionError("Division by zero is not allowed.")
    return a / b


def run_calculator(a: float, b: float, op: str) -> float | str:
    """Dispatch an arithmetic operation by symbol."""
    operations = {
        "+": add,
        "-": subtract,
        "*": multiply,
        "/": divide,
    }
    if op not in operations:
        return f"Error: Unsupported operator '{op}'"
    try:
        return operations[op](a, b)
    except ZeroDivisionError as exc:
        return f"Error: {exc}"


if __name__ == "__main__":
    print("12 + 4 =", run_calculator(12, 4, "+"))
    print("12 - 4 =", run_calculator(12, 4, "-"))
    print("12 * 4 =", run_calculator(12, 4, "*"))
    print("12 / 4 =", run_calculator(12, 4, "/"))
    print("12 / 0 =", run_calculator(12, 0, "/"))
