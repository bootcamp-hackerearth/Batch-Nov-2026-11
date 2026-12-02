import pandas as pd
from pandas.tseries.offsets import DateOffset


def time_split_data(
    snapshots: pd.DataFrame,
    train_end: str,
    valid_months: int = 2,
    test_months: int = 2
):

    # Work on a copy so the original dataset is not modified
    data = snapshots.copy()

    # Convert snapshot_date into datetime format
    data["snapshot_date"] = pd.to_datetime(data["snapshot_date"])

    # Define the final date of the dataset
    end_date = pd.Timestamp(train_end)

    # Calculate the date boundaries
    train_cutoff = end_date - DateOffset(
        months=valid_months + test_months
    )

    valid_cutoff = end_date - DateOffset(
        months=test_months
    )

    # Create training dataset
    train = data[data["snapshot_date"] <= train_cutoff]

    # Create validation dataset
    valid = data[
        (data["snapshot_date"] > train_cutoff) &
        (data["snapshot_date"] <= valid_cutoff)
    ]

    # Create test dataset
    test = data[
        (data["snapshot_date"] > valid_cutoff) &
        (data["snapshot_date"] <= end_date)
    ]

    return train, valid, test
