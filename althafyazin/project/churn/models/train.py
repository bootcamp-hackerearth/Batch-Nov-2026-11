
import pandas as pd


def time_split(
    df,
    train_end,
    valid_months=2,
    test_months=2
):
    train_end = pd.Timestamp(train_end)

    
    train_cutoff = train_end - pd.DateOffset(
        months=valid_months + test_months
    )

    valid_end = train_end - pd.DateOffset(
        months=test_months
    )

    
    train = df[df["snapshot_date"] <= train_cutoff]

    valid = df[
        (df["snapshot_date"] > train_cutoff)
        & (df["snapshot_date"] <= valid_end)
    ]

    test = df[
        (df["snapshot_date"] > valid_end)
        & (df["snapshot_date"] <= train_end)
    ]

    return train, valid, test


def split_features_target(df):
    target = "label_churn"

    X = df.drop(columns=[target, "snapshot_date", "customer_id"])
    y = df[target]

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


