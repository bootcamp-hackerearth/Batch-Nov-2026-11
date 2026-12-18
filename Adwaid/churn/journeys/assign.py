import random


def assign_groups(customer_ids, control_pct=20, seed=42):
    rng = random.Random(seed)

    customers = sorted(customer_ids)
    rng.shuffle(customers)

    control_count = round(len(customers) * control_pct / 100)

    control_ids = set(customers[:control_count])

    assignments = {
        customer_id: "control" if customer_id in control_ids else "treatment"
        for customer_id in sorted(customer_ids)
    }

    return assignments