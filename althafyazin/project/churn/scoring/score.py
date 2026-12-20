
import pandas as pd

from churn.scoring.reasons import (
    generate_reasons,
    generate_top_reason_category
)


class Score:

    def __init__(
        self,
        customer_id,
        score_date,
        churn_probability,
        reason_1,
        reason_2,
        reason_3,
        model_version,
        top_reason_category
    ):
        self.customer_id = customer_id
        self.score_date = score_date
        self.churn_probability = churn_probability
        self.reason_1 = reason_1
        self.reason_2 = reason_2
        self.reason_3 = reason_3
        self.model_version = model_version
        self.top_reason_category = top_reason_category


def score_customers(
    customers,
    score_date,
    model,
    medians,
    features,
    model_version
):
    """
    Generate churn probabilities using the trained LightGBM model
    and assign condition-based churn reason categories.
    """

    scores = []

    if not customers:
        return scores

    # 1. Prepare customer feature data.
    X = pd.DataFrame(customers)

    X = X[features]

    # 2. Convert database values to numeric types.
    X = X.apply(
        pd.to_numeric,
        errors="coerce"
    )

    # 3. Apply medians calculated during model training.
    X = X.fillna(medians)

    if X.isnull().any().any():
        raise ValueError(
            "Missing values remain after scoring preprocessing."
        )

    # 4. Generate actual LightGBM probabilities.
    probabilities = model.predict_proba(
        X,
        num_iteration=model.best_iteration_
    )[:, 1]

    # 5. Generate reasons and categories.
    for customer, probability in zip(
        customers,
        probabilities
    ):

        reasons = generate_reasons(customer)

        while len(reasons) < 3:
            reasons.append(
                "No additional significant risk indicator"
            )

        top_reason_category = generate_top_reason_category(
            customer
        )

        score = Score(
            customer_id=customer["customer_id"],
            score_date=score_date,
            churn_probability=float(probability),
            reason_1=reasons[0],
            reason_2=reasons[1],
            reason_3=reasons[2],
            model_version=model_version,
            top_reason_category=top_reason_category
        )

        scores.append(score)

    return scores
