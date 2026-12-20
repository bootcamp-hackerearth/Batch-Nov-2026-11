import pandas as pd


def test_time_split_has_no_data_leakage():
    data = pd.DataFrame({
        "snapshot_date": pd.to_datetime([
            "2026-05-01",
            "2026-06-01",
            "2026-07-01",
            "2026-08-01",
            "2026-09-01",
            "2026-10-01"
        ])
    })

    train_end = pd.Timestamp("2026-10-01")

    train_cutoff = train_end - pd.DateOffset(months=4)
    valid_cutoff = train_end - pd.DateOffset(months=2)

    train = data[data["snapshot_date"] <= train_cutoff]
    valid = data[
        (data["snapshot_date"] > train_cutoff)
        & (data["snapshot_date"] <= valid_cutoff)
    ]
    test = data[
        (data["snapshot_date"] > valid_cutoff)
        & (data["snapshot_date"] <= train_end)
    ]

    assert train["snapshot_date"].max() <= train_cutoff
    assert valid["snapshot_date"].min() > train_cutoff
    assert valid["snapshot_date"].max() <= valid_cutoff
    assert test["snapshot_date"].min() > valid_cutoff
    assert test["snapshot_date"].max() <= train_end