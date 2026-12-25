import pandas as pd
import pytest

from app.training import (
    _select_model_top_decile,
    _select_baseline_top_decile,
    calculate_baseline_precision,
    calculate_model_precision,
    check_promotion_gate,
    evaluate_promotion_gate
)


def make_test_rows(size=20, matching_indices=(), positive_indices=()):
    matching_indices = set(matching_indices)
    positive_indices = set(positive_indices)
    rows = []
    for index in range(size):
        is_match = index in matching_indices
        rows.append({
            "customer_id": f"C{index:03d}",
            "snapshot_date": pd.Timestamp("2026-01-01")
            + pd.Timedelta(days=index),
            "recency_days": 75 if is_match else 30,
            "frequency_365d": 2 if is_match else 3,
            "label_churn": int(index in positive_indices)
        })
    return pd.DataFrame(rows)


def test_baseline_rule_boundaries():
    data = make_test_rows(matching_indices=[2, 3])
    data.loc[data.customer_id == "C000", ["recency_days", "frequency_365d"]] = [60, 2]
    data.loc[data.customer_id == "C001", ["recency_days", "frequency_365d"]] = [61, 3]
    data.loc[data.customer_id == "C004", ["recency_days", "frequency_365d"]] = [60, 1]

    selected = _select_baseline_top_decile(data)

    assert selected["customer_id"].tolist() == ["C002", "C003"]


def test_baseline_selects_exactly_ten_percent_when_match_count_equals_k():
    data = make_test_rows(matching_indices=[10, 11])

    selected = _select_baseline_top_decile(data)

    assert len(selected) == 2
    assert selected["customer_id"].tolist() == ["C010", "C011"]
    assert calculate_baseline_precision(data) == 0.0


def test_baseline_uses_one_customer_for_test_sets_smaller_than_ten():
    data = make_test_rows(size=5, matching_indices=[4], positive_indices=[4])

    selected = _select_baseline_top_decile(data)

    assert len(selected) == 1
    assert selected["customer_id"].tolist() == ["C004"]
    assert calculate_baseline_precision(data) == 1.0


def test_baseline_fills_decile_when_fewer_than_k_customers_match():
    data = make_test_rows(
        matching_indices=[10],
        positive_indices=[0, 10]
    )

    selected = _select_baseline_top_decile(data)

    assert len(selected) == 2
    assert selected["customer_id"].tolist() == ["C010", "C000"]
    assert calculate_baseline_precision(data) == 1.0


def test_baseline_selects_k_matching_customers_when_more_than_k_match():
    data = make_test_rows(
        matching_indices=[5, 6, 7, 8],
        positive_indices=[5, 7, 8]
    )

    selected = _select_baseline_top_decile(data)

    assert len(selected) == 2
    assert selected["customer_id"].tolist() == ["C005", "C006"]
    assert calculate_baseline_precision(data) == 0.5


def test_baseline_tie_handling_is_deterministic_and_ignores_labels_for_ranking():
    data = make_test_rows(
        matching_indices=[10],
        positive_indices=[0, 10]
    )
    shuffled = data.sample(frac=1, random_state=42)
    reversed_labels = shuffled.assign(
        label_churn=1 - shuffled["label_churn"]
    )

    expected = ["C010", "C000"]
    assert _select_baseline_top_decile(data)["customer_id"].tolist() == expected
    assert _select_baseline_top_decile(shuffled)["customer_id"].tolist() == expected
    assert _select_baseline_top_decile(reversed_labels)["customer_id"].tolist() == expected


def test_model_selects_k_by_probability_and_breaks_cutoff_ties_deterministically():
    data = make_test_rows(
        positive_indices=[4, 19]
    )
    probability_by_customer = {
        customer_id: 0.1 for customer_id in data["customer_id"]
    }
    probability_by_customer.update({
        "C019": 0.9,
        "C004": 0.8,
        "C005": 0.8
    })

    def selected_ids(rows):
        probabilities = [
            probability_by_customer[customer_id]
            for customer_id in rows["customer_id"]
        ]
        positions = _select_model_top_decile(rows, probabilities)
        return rows.iloc[positions]["customer_id"].tolist(), probabilities

    selected, probabilities = selected_ids(data)
    shuffled = data.sample(frac=1, random_state=37).reset_index(drop=True)
    shuffled_selected, shuffled_probabilities = selected_ids(shuffled)
    reversed_labels = data.assign(label_churn=1 - data["label_churn"])
    reversed_selected, _ = selected_ids(reversed_labels)

    assert selected == ["C019", "C004"]
    assert shuffled_selected == selected
    assert reversed_selected == selected
    assert len(selected) == 2
    assert calculate_model_precision(data, probabilities) == 1.0
    assert calculate_model_precision(shuffled, shuffled_probabilities) == 1.0


def test_zero_baseline_matches_returns_zero_and_gate_raises():
    data = make_test_rows()

    assert _select_baseline_top_decile(data).empty
    assert calculate_baseline_precision(data) == 0.0
    with pytest.raises(ValueError, match="baseline_precision must be greater than 0"):
        check_promotion_gate(0.5, 0.0)


def test_promotion_gate():
    assert check_promotion_gate(0.33, 0.30) is True
    assert check_promotion_gate(0.32, 0.30) is False


def test_contract_promotion_gate_returns_lift_and_preserves_equality_case():
    result = evaluate_promotion_gate(0.33, 0.30)

    assert result == {
        "promoted": True,
        "lift_ratio": 1.1,
        "model_precision": 0.33,
        "baseline_precision": 0.30
    }


def test_t04_promotion_gate_examples():
    assert evaluate_promotion_gate(0.31, 0.28) == {
        "promoted": True,
        "lift_ratio": 1.107,
        "model_precision": 0.31,
        "baseline_precision": 0.28
    }
    assert evaluate_promotion_gate(0.29, 0.28) == {
        "promoted": False,
        "lift_ratio": 1.036,
        "model_precision": 0.29,
        "baseline_precision": 0.28
    }
