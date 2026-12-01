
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
