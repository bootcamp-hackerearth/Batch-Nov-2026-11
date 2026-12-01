"""Unit tests for Day 6 customer registry and inventory helpers."""

from churn.data.customer_registry import (
    build_customer_index,
    classify_risk_tier,
    get_eligible_targets,
    summarize_tiers,
)
from practice_day6.inventory_manager import add_item, delete_item, search_item, update_item


def test_customer_registry_workflow() -> None:
    records = [
        {"customer_id": "cust-01", "score": 0.85},
        {"customer_id": "cust-02", "score": 0.45},
        {"customer_id": "cust-03", "score": 0.15},
    ]
    index = build_customer_index(records)
    assert index["CUST-01"]["score"] == 0.85
    assert classify_risk_tier(0.85) == "high"
    assert summarize_tiers(records) == {"high": 1, "medium": 1, "low": 1}

    eligible = get_eligible_targets(["cust-01", "cust-02", "cust-02"], [("CAMP-01", "CUST-01")])
    assert eligible == {"CUST-02"}


def test_inventory_manager_crud() -> None:
    inv: dict[str, dict] = {}
    assert add_item(inv, "sku-1", "USB-C Cable", 10, 9.99) is True
    assert add_item(inv, "SKU-1", "Duplicate", 1, 1.0) is False
    assert len(search_item(inv, "cable")) == 1
    assert update_item(inv, "sku-1", qty=15) is True
    assert inv["SKU-1"]["qty"] == 15
    assert delete_item(inv, "SKU-1") is True
    assert delete_item(inv, "SKU-1") is False
