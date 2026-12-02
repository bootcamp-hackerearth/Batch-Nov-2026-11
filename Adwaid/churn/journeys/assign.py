import random


def assign_group(
    customers: list[dict],
    control_pct: float = 0.20,
    seed: int = 42,
) -> list[dict]:
    try:
        control_pct = float(control_pct)
    except (TypeError, ValueError):
        raise ValueError("control_pct must be a valid number")

    if not (0.10 <= control_pct <= 0.50):
        raise ValueError("control_pct must be between 0.10 and 0.50")

    rng = random.Random(seed)
    assigned = []

    for cust in customers:
        if cust.get("opted_out", False):
            continue
        group = "control" if rng.random() < control_pct else "treatment"
        offer = None if group == "control" else cust.get("offer_code")
        assigned.append({
            "customer_id": cust["customer_id"],
            "group": group,
            "offer_code": offer,
        })

    return assigned


if __name__ == "__main__":
    sample = [
        {"customer_id": "C001", "offer_code": "DISCOUNT_OFFER", "opted_out": False},
        {"customer_id": "C002", "offer_code": "DISCOUNT_OFFER", "opted_out": True},
        {"customer_id": "C003", "offer_code": "REMINDER_OFFER", "opted_out": False},
    ]
    print(assign_group(sample, control_pct=0.20, seed=42))