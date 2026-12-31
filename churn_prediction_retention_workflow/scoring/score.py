import sys
import argparse
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

# Add project root before importing project modules
PROJECT_DIR = Path(__file__).resolve().parents[1]

if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

import joblib
import numpy as np
import pandas as pd
import shap

from database.connection import SessionLocal
from database.model_registry_model import ModelRegistryModel
from database.score_model import ScoreModel

from models.train_lightgbm import FEATURE_COLUMNS
# =========================================
# 1. PROJECT CONFIGURATION
# =========================================

DATASET_PATH = (
    PROJECT_DIR
    / "data"
    / "customer_scoring_snapshot_mysql.csv"
)

OUTPUT_PATH = (
    PROJECT_DIR
    / "scoring"
    / "weekly_customer_scores.csv"
)

HISTORY_DIR = (
    PROJECT_DIR
    / "scoring"
    / "history"
)

FEATURE_NAMES = {
    "recency_days": "Days Since Last Purchase",
    "frequency_365d": "Purchase Frequency",
    "monetary_365d": "Total Spending",
    "avg_basket_365d": "Average Basket Value",
    "days_between_last_two_purchases": "Days Between Last Purchases",
    "share_discount_orders_90d": "Discount Order Share",
    "categories_bought_365d": "Categories Purchased",
    "email_open_rate_90d": "Email Open Rate",
    "app_sessions_30d": "App Sessions",
}


# =========================================
# 2. LOAD MODEL FROM MYSQL REGISTRY
# =========================================

def load_registered_model(mode):

    print("\nLoading model from MySQL registry...")

    with SessionLocal() as session:

        records = (
            session.query(ModelRegistryModel)
            .order_by(
                ModelRegistryModel.trained_at.desc()
            )
            .all()
        )

        if not records:
            raise RuntimeError(
                "No registered models found in MySQL."
            )

        selected_record = None

        if mode == "production":

            for record in records:

                promoted = (
                    record.features.get("promoted", False)
                    if record.features
                    else False
                )

                if promoted:
                    selected_record = record
                    break

            if selected_record is None:
                raise RuntimeError(
                    "Production scoring blocked: "
                    "no promoted model exists in MySQL registry."
                )

        else:

            selected_record = records[0]

        model_version = selected_record.model_version
        model_path = selected_record.file_path

        registered_features = (
            selected_record.features.get(
                "feature_columns", []
            )
            if selected_record.features
            else []
        )

        promoted = (
            selected_record.features.get("promoted", False)
            if selected_record.features
            else False
        )

    # -------------------------------------
    # Validate registered model features
    # -------------------------------------

    if registered_features != FEATURE_COLUMNS:

        raise ValueError(
            "Registered model features do not match "
            "the scoring feature configuration."
        )

    model_path = Path(model_path)

    if not model_path.is_absolute():
        model_path = PROJECT_DIR / model_path

    if not model_path.exists():

        raise FileNotFoundError(
            f"Registered model file not found: {model_path}"
        )

    if mode == "experimental" and not promoted:

        print(
            "\nWARNING: Experimental mode is using "
            "an unapproved model."
        )

    print("Model version:", model_version)
    print("Model path:", model_path)
    print("Promoted:", promoted)
    print("Scoring mode:", mode.upper())

    model = joblib.load(model_path)

    return model, model_version


# =========================================
# 3. LOAD CUSTOMER SCORING DATA
# =========================================

def load_scoring_data():

    print("\nLoading customer scoring snapshot...")

    if not DATASET_PATH.exists():

        raise FileNotFoundError(
            f"Scoring dataset not found: {DATASET_PATH}"
        )

    data = pd.read_csv(DATASET_PATH)

    required_columns = [
        "customer_id",
        "snapshot_date",
    ] + FEATURE_COLUMNS

    missing = (
        set(required_columns) - set(data.columns)
    )

    if missing:

        raise ValueError(
            f"Missing scoring columns: {sorted(missing)}"
        )

    data["snapshot_date"] = pd.to_datetime(
        data["snapshot_date"],
        errors="raise",
    )

    if data["customer_id"].isna().any():

        raise ValueError(
            "Customer IDs contain missing values."
        )

    if data["customer_id"].duplicated().any():

        raise ValueError(
            "Duplicate customer IDs found in scoring snapshot."
        )

    if data[FEATURE_COLUMNS].isna().all().any():

        raise ValueError(
            "At least one scoring feature is entirely missing."
        )

    # Active customers must have at least one purchase
    # during the previous 365 days.

    eligible = data[
        data["frequency_365d"] >= 1
    ].copy()

    if eligible.empty:

        raise ValueError(
            "No eligible customers available for scoring."
        )

    snapshot_dates = eligible["snapshot_date"].unique()

    if len(snapshot_dates) != 1:

        raise ValueError(
            "Scoring dataset must contain exactly one snapshot date."
        )

    snapshot_date = pd.Timestamp(
        snapshot_dates[0]
    ).date()

    print("Snapshot date:", snapshot_date)
    print("Total customers:", len(data))
    print("Eligible customers:", len(eligible))

    return eligible, snapshot_date


# =========================================
# 4. CALCULATE SHAP VALUES
# =========================================

def calculate_shap_values(model, X):

    print("\nCalculating SHAP explanations...")

    explainer = shap.TreeExplainer(model)

    shap_output = explainer.shap_values(X)

    if isinstance(shap_output, shap.Explanation):

        shap_output = shap_output.values

    if isinstance(shap_output, list):

        shap_output = shap_output[1]

    elif (
        isinstance(shap_output, np.ndarray)
        and shap_output.ndim == 3
    ):

        shap_output = shap_output[:, :, 1]

    shap_output = np.asarray(shap_output)

    if shap_output.shape != X.shape:

        raise ValueError(
            f"Unexpected SHAP output shape: "
            f"{shap_output.shape}"
        )

    return shap_output


# =========================================
# 5. GENERATE TOP THREE REASONS
# =========================================

def get_top_reasons(shap_row):

    top_indices = np.argsort(
        np.abs(shap_row)
    )[::-1][:3]

    reasons = []

    for index in top_indices:

        feature = FEATURE_COLUMNS[index]

        impact = float(shap_row[index])

        if impact > 0:

            direction = "Increases churn risk"

        elif impact < 0:

            direction = "Decreases churn risk"

        else:

            direction = "No meaningful impact"

        reasons.append(
            f"{FEATURE_NAMES[feature]}: {direction}"
        )

    return reasons


# =========================================
# 6. GENERATE CUSTOMER SCORES
# =========================================

def generate_scores(
    model,
    customers,
    snapshot_date,
    model_version,
    mode,
):

    print("\nGenerating churn probabilities...")

    X = customers[FEATURE_COLUMNS]

    probabilities = model.predict_proba(X)[:, 1]

    shap_values = calculate_shap_values(
        model,
        X,
    )

    results = []

    scored_at = datetime.now(
        timezone.utc
    ).isoformat()

    for index, (_, customer) in enumerate(
        customers.iterrows()
    ):

        reasons = get_top_reasons(
            shap_values[index]
        )

        results.append({

            "customer_id": str(
                customer["customer_id"]
            ),

            "score_date": snapshot_date.isoformat(),

            "churn_probability": round(
                float(probabilities[index]),
                6,
            ),

            "reason_1": reasons[0],
            "reason_2": reasons[1],
            "reason_3": reasons[2],

            "model_version": model_version,

            "scoring_mode": mode,

            "scored_at": scored_at,
        })

    return pd.DataFrame(results)


# =========================================
# 7. SAVE SCORES TO MYSQL
# =========================================

def save_scores_to_mysql(results):

    print("\nSaving customer scores to MySQL...")

    session = SessionLocal()

    try:

        for _, row in results.iterrows():

            record = ScoreModel(

                customer_id=str(
                    row["customer_id"]
                ),

                score_date=pd.Timestamp(
                    row["score_date"]
                ).date(),

                # MySQL score column uses Numeric(5,4).
                churn_probability=Decimal(
                    str(row["churn_probability"])
                ).quantize(
                    Decimal("0.0001")
                ),

                reason_1=row["reason_1"],
                reason_2=row["reason_2"],
                reason_3=row["reason_3"],

                model_version=row["model_version"],
            )

            # Merge handles an existing composite primary key:
            # customer_id + score_date.

            session.merge(record)

        session.commit()

        print(
            "Successfully saved",
            len(results),
            "customer scores to MySQL.",
        )

    except Exception:

        session.rollback()

        raise

    finally:

        session.close()


# =========================================
# 8. SAVE CSV AND SCORING HISTORY
# =========================================

def save_scores(results, snapshot_date):

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    HISTORY_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    results.to_csv(
        OUTPUT_PATH,
        index=False,
    )

    run_timestamp = datetime.now(
        timezone.utc
    ).strftime("%Y%m%dT%H%M%S%fZ")

    history_filename = (
        f"weekly_customer_scores_"
        f"{snapshot_date.strftime('%Y-%m-%d')}_"
        f"{run_timestamp}.csv"
    )

    history_path = HISTORY_DIR / history_filename

    results.to_csv(
        history_path,
        index=False,
    )

    print("\nSCORING OUTPUTS SAVED")

    print("Latest scores:", OUTPUT_PATH)

    print("Historical scores:", history_path)


# =========================================
# 9. MAIN EXECUTION
# =========================================

def main():

    parser = argparse.ArgumentParser(
        description="F-05 Weekly Customer Churn Scoring"
    )

    parser.add_argument(
        "--mode",
        choices=["experimental", "production"],
        default="production",
    )

    args = parser.parse_args()

    print("=" * 65)
    print("MYSQL CUSTOMER CHURN SCORING")
    print("=" * 65)

    # 1. Load registered model

    model, model_version = load_registered_model(
        args.mode
    )

    # 2. Load latest scoring dataset

    customers, snapshot_date = load_scoring_data()

    # 3. Generate probabilities and SHAP explanations

    results = generate_scores(
        model=model,
        customers=customers,
        snapshot_date=snapshot_date,
        model_version=model_version,
        mode=args.mode,
    )

    # 4. Persist scores in MySQL

    save_scores_to_mysql(results)

    # 5. Preserve CSV output

    save_scores(
        results,
        snapshot_date,
    )

    # -------------------------------------
    # SUMMARY
    # -------------------------------------

    print("\nSAMPLE CUSTOMER SCORES")

    print(
        results.head(5).to_string(index=False)
    )

    print("\nSCORING SUMMARY")

    print("Total customers scored:", len(results))

    print("Model version:", model_version)

    print("Scoring mode:", args.mode)

    print(
        "Average churn probability:",
        round(
            results["churn_probability"].mean(),
            4,
        ),
    )

    print("\n" + "=" * 65)

    print("CUSTOMER SCORING COMPLETED SUCCESSFULLY")

    print("=" * 65)


if __name__ == "__main__":
    main()
