
from pathlib import Path
from datetime import date

import pandas as pd

from journeys.journey_assignment import assign_journeys


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"

scores = pd.read_csv(
    BASE_DIR / "scoring" / "weekly_customer_scores.csv"
)

customers = pd.read_csv(
    DATA_DIR / "customers.csv"
)

assignments = assign_journeys(
    scores=scores,
    customers=customers,
    campaign_id="CAMPAIGN_001",
    entered_at=date(2025, 10, 1),
)

print("\n--- JOURNEY ASSIGNMENT RESULTS ---")
print("Total scored customers:", len(scores))
print("Eligible journey customers:", len(assignments))

if not assignments.empty:
    print("\nGroup distribution:")
    print(assignments["group"].value_counts().to_string())

    print("\nOffer distribution:")
    print(assignments["offer_code"].value_counts(dropna=False).to_string())

    print("\nControl group receiving offers:")
    print(
        assignments.loc[
            assignments["group"] == "control",
            "offer_code",
        ].notna().sum()
    )

    print("\nSample assignments:")
    print(assignments.head(10).to_string(index=False))
else:
    print("\nNo customers currently meet all journey eligibility rules.")
    print("This is a valid result, not an error.")
