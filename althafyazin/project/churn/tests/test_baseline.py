from churn.models.baseline import predict_baseline


def test_predicts_churn_when_both_conditions_are_met():
    assert predict_baseline(75, 2) is True


def test_does_not_predict_churn_when_recency_is_60():
    assert predict_baseline(60, 2) is False


def test_does_not_predict_churn_when_frequency_is_above_2():
    assert predict_baseline(90, 3) is False


def test_does_not_predict_churn_when_recency_is_below_60():
    assert predict_baseline(45, 1) is False