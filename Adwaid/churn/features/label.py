from datetime import datetime


def _parse_date(date_str: str) -> datetime:
    return datetime.strptime(date_str.strip()[:10], "%Y-%m-%d")


def compute_churn_label(
    snapshot_date: str,
    purchase_dates: list[str],
    lookback_days: int = 365,
    churn_window_days: int = 90,
) -> str:
    # R-01: Churned if there is at least one prior purchase and no purchase in the 90 days after snapshot
    if lookback_days <= 0 or churn_window_days <= 0:
        raise ValueError("lookback_days and churn_window_days must be positive")

    d = _parse_date(snapshot_date)
    had_prior_purchase = False
    had_future_purchase = False

    for raw_dt in purchase_dates:
        p_dt = _parse_date(raw_dt)
        delta_days = (p_dt - d).days

        if -lookback_days <= delta_days <= 0:
            had_prior_purchase = True
        if 0 < delta_days <= churn_window_days:
            had_future_purchase = True

    if had_prior_purchase and not had_future_purchase:
        return "churned"
    return "retained"


if __name__ == "__main__":
    sample_purchases = ["2026-04-10", "2026-09-01"]
    print("Label:", compute_churn_label("2026-10-01", sample_purchases)) #R-01