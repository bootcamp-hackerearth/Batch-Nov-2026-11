"""W1D3 (S1-T08) Guided Hands-On: Variables, types, calculator, and grade classifier."""


def inspect_types() -> None:
    samples: list[object] = [10, 3.14, "RET-CP-05", True, None]
    for value in samples:
        print(f"value={value!r} -> type={type(value).__name__}")


def calculate(a: float, b: float, op: str) -> float:
    if op == "+":
        return a + b
    if op == "-":
        return a - b
    if op == "*":
        return a * b
    if op == "/":
        if b == 0:
            raise ZeroDivisionError("Cannot divide by zero.")
        return a / b
    raise ValueError(f"Unsupported operator: {op}")


def classify_grade(score: float) -> str:
    if score < 0 or score > 100:
        raise ValueError("Score must be between 0 and 100.")
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= 60:
        return "D"
    return "F"


def run_demo() -> None:
    inspect_types()
    for a, b, op in [(12, 4, "+"), (12, 4, "-"), (12, 4, "*"), (12, 4, "/"), (12, 0, "/")]:
        try:
            result = calculate(a, b, op)
            print(f"{a} {op} {b} = {result}")
        except ZeroDivisionError as exc:
            print(f"{a} {op} {b} -> Error: {exc}")

    for s in [95, 84, 73, 62, 45]:
        print(f"score={s} -> grade={classify_grade(s)}")


if __name__ == "__main__":
    run_demo()
