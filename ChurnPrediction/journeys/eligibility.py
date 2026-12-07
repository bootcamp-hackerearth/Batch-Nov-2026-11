import pandas as pd
from config import SCORE_THRESHOLD
# list
ELIGIBLE_VALUE_BANDS = ["Gold", "Platinum"]
# functions and type hints
def check_journey_eligibility(data: pd.DataFrame) -> pd.DataFrame:
    """Identify high-risk Gold and Platinum customers for retention journeys."""

    result = data.copy()
    result["journey_eligible"] = (
        (result["risk_score"] >= SCORE_THRESHOLD)
        & (result["customer_value_band"].isin(ELIGIBLE_VALUE_BANDS))
    )

    return result