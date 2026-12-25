import pandas as pd


def time_split(
    df,
    train_end,
    train_months=6,
    valid_months=2,
    test_months=2
):
    """
    Split data chronologically using the latest
    train + validation + test snapshots.
    """

    df = df.copy()

    df["snapshot_date"] = pd.to_datetime(
        df["snapshot_date"]
    )

    train_end = pd.Timestamp(train_end)

    available = df[
        df["snapshot_date"] <= train_end
    ]

    dates = sorted(
        available["snapshot_date"].unique()
    )

    required = (
        train_months
        + valid_months
        + test_months
    )

    if len(dates) < required:
        raise ValueError(
            f"Need at least {required} snapshots, "
            f"but found {len(dates)}."
        )

    selected_dates = dates[-required:]

    train_dates = selected_dates[:train_months]

    valid_dates = selected_dates[
        train_months:train_months + valid_months
    ]

    test_dates = selected_dates[
        train_months + valid_months:
    ]

    train = available[
        available["snapshot_date"].isin(train_dates)
    ]

    valid = available[
        available["snapshot_date"].isin(valid_dates)
    ]

    test = available[
        available["snapshot_date"].isin(test_dates)
    ]

    return train, valid, test


def split_features_target(df):

    X = df.drop(
        columns=[
            "label_churn",
            "snapshot_date",
            "customer_id",
            "loyalty_points_balance"
        ],
        errors="ignore"
    )

    y = df["label_churn"].astype(int)

    return X, y


def calculate_positive_class_weight(y):

    positive_count = (y == 1).sum()
    negative_count = (y == 0).sum()

    if positive_count == 0:
        raise ValueError(
            "Cannot calculate positive class weight: "
            "no positive samples found."
        )

    return negative_count / positive_count


def prepare_datasets(
    df,
    train_end,
    train_months=6,
    valid_months=2,
    test_months=2,
    return_medians=False
):
    """
    Split the dataset and impute missing values
    using training-set medians only.

    When return_medians=True, also return the
    medians calculated from the training dataset.
    """

    train, valid, test = time_split(
        df,
        train_end=train_end,
        train_months=train_months,
        valid_months=valid_months,
        test_months=test_months
    )

    X_train, y_train = split_features_target(train)
    X_valid, y_valid = split_features_target(valid)
    X_test, y_test = split_features_target(test)

    # Convert all model features to numeric types.
    X_train = X_train.apply(
        pd.to_numeric,
        errors="coerce"
    )

    X_valid = X_valid.apply(
        pd.to_numeric,
        errors="coerce"
    )

    X_test = X_test.apply(
        pd.to_numeric,
        errors="coerce"
    )

    # Calculate medians using training data only.
    medians = X_train.median()

    # Fill missing values using training medians.
    X_train = X_train.fillna(medians)
    X_valid = X_valid.fillna(medians)
    X_test = X_test.fillna(medians)

    # Verify that no missing values remain.
    if (
        X_train.isnull().any().any()
        or X_valid.isnull().any().any()
        or X_test.isnull().any().any()
    ):
        raise ValueError(
            "Missing values remain after preprocessing."
        )

    # Return seven values when medians are requested.
    if return_medians:
        return (
            X_train,
            X_valid,
            X_test,
            y_train,
            y_valid,
            y_test,
            medians
        )

    # Otherwise, return six values.
    return (
        X_train,
        X_valid,
        X_test,
        y_train,
        y_valid,
        y_test
    )
