def test_label_rule():

    purchases_before_snapshot = [-100]

    purchases_after_snapshot = []

    label_churn = (
        len(purchases_before_snapshot) > 0
        and len(purchases_after_snapshot) == 0
    )

    assert label_churn is True