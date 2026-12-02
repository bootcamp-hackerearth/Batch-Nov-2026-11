from datetime import datetime


def compute_customer_features(
    snapshot_date: str,
    purchases: list[dict],
    lookback_days: int = 365,
) -> dict[str, float | int]:
    snap_dt = datetime.strptime(snapshot_date, "%Y-%m-%d")
    valid = []

    for p in purchases:
        p_dt = datetime.strptime(p["date"], "%Y-%m-%d")
        days_ago = (snap_dt - p_dt).days
        if 0 <= days_ago <= lookback_days:
            valid.append((days_ago, float(p["amount"])))

    if not valid:
        return {
            "recency_days": lookback_days,
            "frequency_365d": 0,
            "monetary_365d": 0.0,
            "avg_basket_365d": 0.0,
        }

    recency_days = min(d for d, _ in valid)
    frequency_365d = len(valid)
    monetary_365d = sum(amt for _, amt in valid)
    avg_basket_365d = monetary_365d / frequency_365d

    return {
        "recency_days": recency_days,
        "frequency_365d": frequency_365d,
        "monetary_365d": monetary_365d,
        "avg_basket_365d": avg_basket_365d,
    }


if __name__ == "__main__":
    sample = [
        {"date": "2026-09-10", "amount": 500.0},
        {"date": "2026-10-15", "amount": 1500.0},
        {"date": "2026-11-20", "amount": 9999.0},
    ]
    print(compute_customer_features("2026-11-01", sample))