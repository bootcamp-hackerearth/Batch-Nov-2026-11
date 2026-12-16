def test_no_leakage():

    snapshot_day = 0

    purchases = [-100, -50, 5]

    features = [
        purchase
        for purchase in purchases
        if purchase <= snapshot_day
    ]

    assert features == [-100, -50]

    assert 5 not in features