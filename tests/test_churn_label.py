import pandas as pd

def test_churn_label_rule():
    data = pd.DataFrame({
        "purchases_previous_365d": [2, 3, 0],
        "purchases_next_90d": [0, 1, 0]
    })

    expected = [1, 0, 0]

    actual = (
        (data["purchases_previous_365d"] >= 1)
        & (data["purchases_next_90d"] == 0)
    ).astype(int).tolist()

    assert actual == expected
