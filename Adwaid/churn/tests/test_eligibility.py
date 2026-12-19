from Adwaid.churn.journeys.eligibility import is_eligible

def test_t05_silver_not_eligible():
    assert is_eligible(0.60, "Silver") is False


def test_gold_eligible():
    assert is_eligible(0.60, "Gold") is True


def test_platinum_eligible():
    assert is_eligible(0.80, "Platinum") is True


def test_below_threshold_not_eligible():
    assert is_eligible(0.59, "Gold") is False