from Adwaid.churn.reporting.guardrail import check_guardrail


def test_t08_guardrail_fails():
    result = check_guardrail(9000, 100000)
    assert result is False


def test_guardrail_passes():
    result = check_guardrail(7000, 100000)
    assert result is True


def test_guardrail_boundary():
    result = check_guardrail(8000, 100000)
    assert result is True