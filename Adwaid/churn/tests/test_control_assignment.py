from Adwaid.churn.journeys.assign import assign_groups


def test_t06_reproducible_assignment():
    customers = [f"C{i:03d}" for i in range(100)]

    result1 = assign_groups(customers, control_pct=20, seed=42)
    result2 = assign_groups(customers, control_pct=20, seed=42)

    assert result1 == result2


def test_control_percentage():
    customers = [f"C{i:03d}" for i in range(100)]

    assignments = assign_groups(customers, control_pct=20, seed=42)

    control_count = list(assignments.values()).count("control")

    assert control_count == 20


def test_no_duplicate_assignment():
    customers = [f"C{i:03d}" for i in range(100)]

    assignments = assign_groups(customers, control_pct=20, seed=42)

    assert len(assignments) == 100