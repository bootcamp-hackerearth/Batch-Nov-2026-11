"""Guided lab: Type-annotated helpers and safe HTTP GET client using requests (S1-T35)."""

from typing import Any
from unittest.mock import Mock, patch

import requests


def summarize_orders(orders: list[dict[str, float]]) -> dict[str, float]:
    """Return total revenue and order count from a list of order dicts."""
    total_amount = round(sum(order.get("amount", 0.0) for order in orders), 2)
    return {
        "order_count": float(len(orders)),
        "total_amount": total_amount,
    }


def find_customer_email(records: dict[str, str], customer_id: str) -> str | None:
    """Look up a customer's email by ID, returning None if not found."""
    return records.get(customer_id.strip().upper())


def fetch_public_post(post_id: int, timeout: float = 5.0) -> dict[str, Any]:
    """Fetch a post from JSONPlaceholder safely with timeout and error handling."""
    url = f"https://jsonplaceholder.typicode.com/posts/{post_id}"
    try:
        response = requests.get(url, timeout=timeout)
        response.raise_for_status()
        payload: dict[str, Any] = response.json()
        return payload
    except requests.RequestException as exc:
        return {"error": str(exc), "post_id": post_id}


if __name__ == "__main__":
    summary = summarize_orders([{"amount": 49.5}, {"amount": 100.25}])
    assert summary == {"order_count": 2.0, "total_amount": 149.75}

    emails = {"CUST-01": "edwin@example.com"}
    assert find_customer_email(emails, " cust-01 ") == "edwin@example.com"
    assert find_customer_email(emails, "CUST-99") is None

    # Mock network call in __main__ so offline verification always passes cleanly.
    mock_resp = Mock()
    mock_resp.json.return_value = {"id": 1, "title": "Sample Post"}
    mock_resp.raise_for_status.return_value = None

    with patch("requests.get", return_value=mock_resp):
        post = fetch_public_post(1, timeout=5.0)
        assert post["id"] == 1
        assert post["title"] == "Sample Post"

    with patch("requests.get", side_effect=requests.Timeout("Timed out")):
        err_post = fetch_public_post(1, timeout=0.1)
        assert "error" in err_post

    print("All Day 12 typing & API lab assertions passed!")
