def calculate(a: float, b: float, op: str) -> float | str:
    if op == "+":
        return a + b
    elif op == "-":
        return a - b
    elif op == "*":
        return a * b
    elif op == "/":
        if b == 0:
            return "Error: Division by zero is not allowed."
        return a / b
    return f"Error: Unsupported operator '{op}'"


if __name__ == "__main__":
    print("10 + 5 =", calculate(10, 5, "+"))
    print("10 - 5 =", calculate(10, 5, "-"))
    print("10 * 5 =", calculate(10, 5, "*"))
    print("10 / 2 =", calculate(10, 2, "/"))
    print("10 / 0 =", calculate(10, 0, "/"))
