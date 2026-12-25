from flask import Blueprint, jsonify
from sqlalchemy import desc, select, delete, insert
import joblib
import pandas as pd
from ..database import get_engine
from ..models import (
    SnapshotFeature,
    latest_promoted_model_statement,
    score
)
from ..training import FEATURE_COLUMNS


def generate_customer_scores():
    with get_engine().connect() as connection:
        # Get the latest model that satisfies the R-03 promotion gate.
        model_info = connection.execute(
            latest_promoted_model_statement()
        ).mappings().first()

        if model_info is None:
            raise LookupError("No promoted model available")

        # Get customer snapshots
        rows = connection.execute(
            select(
                SnapshotFeature.customer_id,
                SnapshotFeature.snapshot_date,
                *[
                    getattr(SnapshotFeature, feature)
                    for feature in FEATURE_COLUMNS
                ]
            )
        ).mappings().all()

    if not rows:
        raise ValueError("No customer snapshots found")

    # Keep only the latest snapshot for each customer
    data = pd.DataFrame(rows)
    data = (
        data.sort_values("snapshot_date")
        .groupby("customer_id")
        .tail(1)
        .copy()
    )

    # Load the latest trained model
    model = joblib.load(model_info["file_path"])

    # Generate churn probabilities
    X = data[FEATURE_COLUMNS].apply(pd.to_numeric, errors="coerce")    
    probabilities = model.predict_proba(X)[:, 1]

    score_date = data["snapshot_date"].max()

    records = []

    for (_, customer), probability in zip(data.iterrows(), probabilities):
        reasons = []

        if customer["recency_days"] > 60:
            reasons.append("No recent purchase activity")
        if customer["frequency_365d"] <= 2:
            reasons.append("Low purchase frequency")
        if customer["share_discount_orders_90d"] > 0.5:
            reasons.append("High dependence on discounts")

        while len(reasons) < 3:
            reasons.append("Customer activity indicates churn risk")

        records.append({
            "customer_id": customer["customer_id"],
            "score_date": score_date,
            "churn_probability": round(float(probability), 4),
            "reason_1": reasons[0],
            "reason_2": reasons[1],
            "reason_3": reasons[2],
            "model_version": model_info["model_version"]
        })

    # Replace scores for this scoring date
    with get_engine().begin() as connection:
        connection.execute(
            delete(score).where(score.c.score_date == score_date)
        )
        connection.execute(insert(score), records)

    return len(records)
customers = Blueprint("customers", __name__)


@customers.get("/api/v1/customers/<customer_id>/score")
def get_customer_score(customer_id):
    with get_engine().connect() as connection:
        customer = connection.execute(
            select(SnapshotFeature.customer_id)
            .where(SnapshotFeature.customer_id == customer_id)
            .limit(1)
        ).first()

        if customer is None:
            return jsonify({
                "detail": "Unknown or inactive customer"
            }), 404

        result = connection.execute(
            select(score)
            .where(score.c.customer_id == customer_id)
            .order_by(desc(score.c.score_date))
            .limit(1)
        ).mappings().first()

    if result is None:
        return jsonify({
            "detail": "No churn score found for this customer"
        }), 404

    score_date = result["score_date"]
    if hasattr(score_date, "isoformat"):
        score_date = score_date.isoformat()

    return jsonify({
        "churn_probability": float(result["churn_probability"]),
        "reasons": [
            result["reason_1"],
            result["reason_2"],
            result["reason_3"]
        ],
        "score_date": score_date
    })


@customers.post("/api/v1/scores/generate")
def create_customer_scores():
    try:
        count = generate_customer_scores()
        return jsonify({
            "message": "Customer scores generated successfully",
            "customers_scored": count
        }), 200
    except LookupError as error:
        return jsonify({"detail": str(error)}), 409
    except Exception as error:
        return jsonify({"detail": str(error)}), 500
