from churn.models.baseline import predict_baseline
from churn.scoring.reasons import generate_reasons

class Score:
    def __init__(
        self,
        customer_id,
        score_date,
        churn_probability,
        reason_1,
        reason_2,
        reason_3,
        model_version
    ):
        self.customer_id = customer_id
        self.score_date = score_date
        self.churn_probability = churn_probability
        self.reason_1 = reason_1
        self.reason_2 = reason_2
        self.reason_3 = reason_3
        self.model_version = model_version
def score_customers(customers, score_date):
    scores = []

    for customer in customers:
    
        if customer["frequency_365d"] < 1:
            continue

  
        is_at_risk = predict_baseline(
            customer["recency_days"],
            customer["frequency_365d"]
        )

        churn_probability = 0.75 if is_at_risk else 0.25

        reasons = generate_reasons(customer)

  
        while len(reasons) < 3:
            reasons.append("No additional significant risk indicator")

        score = Score(
            customer_id=customer["customer_id"],
            score_date=score_date,
            churn_probability=churn_probability,
            reason_1=reasons[0],
            reason_2=reasons[1],
            reason_3=reasons[2],
            model_version="SIMULATED-DEMO"
        )

        scores.append(score)

    return scores
