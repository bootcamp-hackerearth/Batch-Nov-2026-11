from datetime import date
from Adwaid.churn.config import ACTIVE_DAYS, CHURN_DAYS


def _to_date(value) -> date:
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value))


def compute_churn_label(snapshot_date, purchase_dates) -> str:
    snap = _to_date(snapshot_date)
    active_start = date.fromordinal(snap.toordinal() - ACTIVE_DAYS)
    churn_end = date.fromordinal(snap.toordinal() + CHURN_DAYS)

    has_prior_purchase = False
    has_post_purchase = False

    for raw_dt in purchase_dates:
        dt = _to_date(raw_dt)
        if active_start <= dt <= snap:
            has_prior_purchase = True
        if snap < dt <= churn_end:
            has_post_purchase = True

    if has_prior_purchase and not has_post_purchase:
        return "churned"
    return "retained"