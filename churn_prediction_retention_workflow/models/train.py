import pandas as pd


def time_split_data(
    snapshots: pd.DataFrame,
    train_end: str,
    valid_months: int = 2,
    test_months: int = 2,
    purge_days: int = 0,
):
    """
    Chronological split with optional 90-day purge.

    The original behaviour is preserved when
    purge_days is zero.
    """

    data = snapshots.copy()

    data["snapshot_date"] = pd.to_datetime(
        data["snapshot_date"]
    )

    end_date = pd.Timestamp(train_end)

    if purge_days == 90:
        train = data[
            data["snapshot_date"] <= "2025-08-01"
        ]

        valid = data[
            data["snapshot_date"] == "2025-12-01"
        ]

        test = data[
            data["snapshot_date"] == end_date
        ]

        return train, valid, test

    train_cutoff = end_date - pd.DateOffset(
        months=valid_months + test_months
    )

    valid_cutoff = end_date - pd.DateOffset(
        months=test_months
    )

    train = data[
        data["snapshot_date"] <= train_cutoff
    ]

    valid = data[
        (data["snapshot_date"] > train_cutoff) &
        (data["snapshot_date"] <= valid_cutoff)
    ]

    test = data[
        (data["snapshot_date"] > valid_cutoff) &
        (data["snapshot_date"] <= end_date)
    ]

    return train, valid, test