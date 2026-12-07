from churn.config import SCORE_THRESHOLD

ELIGIBLE_VALUE_BANDS = {"Gold", "Platinum"}


def has_marketing_consent(consent_records, golden_id):
    marketing_records = [
        record for record in consent_records
        if record["golden_id"] == golden_id
        and record["purpose"] == "marketing"
    ]

    if not marketing_records:
        return False

    latest_record = max(
        marketing_records,
        key=lambda record: record["changed_at"]
    )

    return latest_record["granted"] is True


def is_eligible_for_journey(customer, consent_records):
    return (
        customer["churn_probability"] >= SCORE_THRESHOLD
        and customer["customer_value_band"] in ELIGIBLE_VALUE_BANDS
        and has_marketing_consent(
            consent_records,
            customer["golden_id"]
        )
    )