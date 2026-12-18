
import random

from churn.journeys.eligibility import is_eligible_for_journey


def select_offer_code(top_reason_category):
    """
    Select an offer based on the customer's main churn reason.
    """

    offer_mapping = {
        "price": "DISCOUNT_10",
        "category": "CATEGORY_REC",
        "recency": "REMINDER_VIP"
    }

    if top_reason_category not in offer_mapping:
        raise ValueError(
            f"Unsupported reason category: {top_reason_category}"
        )

    return offer_mapping[top_reason_category]


def create_campaign_assignments(
    scores,
    customers,
    campaign_id,
    control_pct=20,
    seed=42,
    entered_at="2026-11-11",
    min_probability=0.60
):
    """
    Create campaign assignments for eligible customers.

    Eligible customers are randomly divided into:
    - Control: receives no offer.
    - Treatment: receives an offer based on their churn reason.
    """

    # Step 1: Validate control percentage
    if not 10 <= control_pct <= 50:
        raise ValueError("control_pct must be between 10 and 50")

    # Step 2: Create a customer lookup using customer_id
    customer_lookup = {
        customer["customer_id"]: customer
        for customer in customers
    }

    # Step 3: Find eligible customers
    eligible_scores = []

    for score in scores:
        customer = customer_lookup.get(score["customer_id"])

        if customer is None:
            continue

        if is_eligible_for_journey(
            score,
            customer,
            min_probability
        ):
            eligible_scores.append(score)

    # Step 4: Sort eligible customer IDs for deterministic ordering
    eligible_scores.sort(key=lambda score: score["customer_id"])

    eligible_ids = [
        score["customer_id"]
        for score in eligible_scores
    ]

    # Step 5: Select control group members using a fixed seed
    control_count = round(
        len(eligible_ids) * control_pct / 100
    )

    rng = random.Random(seed)

    control_ids = set(
        rng.sample(eligible_ids, k=control_count)
    )

    # Step 6: Create assignments
    assignments = []

    for score in eligible_scores:
        customer_id = score["customer_id"]

        if customer_id in control_ids:
            group = "control"
            offer_code = None
        else:
            group = "treatment"
            offer_code = select_offer_code(
                score["top_reason_category"]
            )

        assignments.append({
            "customer_id": customer_id,
            "group": group,
            "offer_code": offer_code,
            "entered_at": entered_at,
            "retained_90d": None
        })

    # Step 7: Return campaign summary
    treatment_count = len(eligible_ids) - control_count

    return {
        "campaign_id": campaign_id,
        "eligible": len(eligible_ids),
        "treatment": treatment_count,
        "control": control_count,
        "assignments": assignments
    }
