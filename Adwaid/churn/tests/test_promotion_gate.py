def can_promote(model_precision, baseline_precision):
    return model_precision >= baseline_precision * 1.10


def test_promotion_gate_accept():
    assert can_promote(0.31, 0.28) is True


def test_promotion_gate_reject():
    assert can_promote(0.29, 0.28) is False