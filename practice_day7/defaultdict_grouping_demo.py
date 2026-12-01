"""Group records by key using collections.defaultdict(list)."""

from collections import defaultdict


def group_by_segment(records: list[dict]) -> dict[str, list[str]]:
    """Group customer IDs by their risk segment."""
    grouped: defaultdict[str, list[str]] = defaultdict(list)
    for rec in records:
        grouped[rec["segment"]].append(rec["customer_id"])
    return dict(grouped)


if __name__ == "__main__":
    sample_records = [
        {"customer_id": "CUST-01", "segment": "high"},
        {"customer_id": "CUST-02", "segment": "low"},
        {"customer_id": "CUST-03", "segment": "high"},
        {"customer_id": "CUST-04", "segment": "medium"},
        {"customer_id": "CUST-05", "segment": "low"},
    ]
    print("Grouped segments:", group_by_segment(sample_records))
