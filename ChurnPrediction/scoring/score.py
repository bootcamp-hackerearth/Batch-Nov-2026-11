import pandas as pd
import shap
from features.features import Score
from scoring.reasons import generate_top_reasons

def score_active_customers(
    data,
    model,
    feature_columns,
    score_date,
    model_version
):
    active_customers = data[data["frequency_365d"] >= 1].copy()

    if active_customers.empty:
        return []

    X = active_customers[feature_columns]

    probabilities = model.predict_proba(X)[:, 1]

    explainer = shap.TreeExplainer(model)
    shap_values = explainer.shap_values(X)

    if isinstance(shap_values, list):
        shap_values = shap_values[-1]

    if len(shap_values.shape) == 3:
        shap_values = shap_values[:, :, -1]

    if isinstance(score_date, pd.Timestamp):
        score_date = score_date.date()

    scores = []

    for index, (_, customer) in enumerate(active_customers.iterrows()):

        reasons = generate_top_reasons(
            shap_values[index],
            customer,
            feature_columns
        )

        score = Score(
            customer_id=customer["customer_id"],
            score_date=score_date,
            churn_probability=float(probabilities[index]),
            reason_1=reasons[0],
            reason_2=reasons[1],
            reason_3=reasons[2],
            model_version=model_version
        )

        scores.append(score)

    return scores