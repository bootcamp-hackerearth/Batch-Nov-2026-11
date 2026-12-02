import random


def assign_group(
    customer_ids: list[str],
    control_pct: float = 0.20,
    seed: int = 42,
) -> dict[str, str]:
    rng = random.Random(seed)
    result: dict[str, str] = {}

    for cid in sorted(customer_ids):
        result[cid] = "control" if rng.random() < control_pct else "treatment"

    return result


if __name__ == "__main__":
    sample = ["C001", "C002", "C003", "C004", "C005", "C006", "C007", "C008", "C009", "C010"]
    print(assign_group(sample, control_pct=0.20, seed=42))