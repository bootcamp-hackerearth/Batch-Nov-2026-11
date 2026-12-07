"""Unit tests for Day 12: type-annotated helpers and ExternalSignalsClient."""

from unittest.mock import Mock, patch

import pytest
import requests

from churn.data.api_client import ExternalSignalsClient, ExternalSignalsError
from practice_day12.typing_and_api_lab import find_customer_email, summarize_orders


def test_external_signals_client_success() -> None:
    mock_resp = Mock()
    mock_resp.raise_for_status.return_value = None
    mock_resp.json.return_value = {"retail_index": 104.5, "region": "US"}

    client = ExternalSignalsClient(default_timeout=3.0)
    with patch("churn.data.api_client.requests.get", return_value=mock_resp) as mock_get:
        data = client.fetch_macro_retail_index("https://api.example.com/macro")

    mock_get.assert_called_once_with("https://api.example.com/macro", timeout=3.0)
    assert data == {"retail_index": 104.5, "region": "US"}


def test_external_signals_client_http_500() -> None:
    mock_resp = Mock()
    mock_resp.raise_for_status.side_effect = requests.HTTPError("500 Server Error")

    client = ExternalSignalsClient()
    with patch("churn.data.api_client.requests.get", return_value=mock_resp):
        with pytest.raises(ExternalSignalsError, match="Failed to fetch"):
            client.fetch_macro_retail_index("https://api.example.com/macro")


def test_external_signals_client_timeout() -> None:
    client = ExternalSignalsClient()
    with patch(
        "churn.data.api_client.requests.get",
        side_effect=requests.Timeout("Read timed out"),
    ):
        with pytest.raises(ExternalSignalsError, match="timed out"):
            client.fetch_macro_retail_index("https://api.example.com/macro", timeout=1.5)


def test_practice_day12_typing_helpers() -> None:
    summary = summarize_orders([{"amount": 25.0}, {"amount": 75.5}])
    assert summary == {"order_count": 2.0, "total_amount": 100.5}

    emails = {"CUST-01": "a@example.com"}
    assert find_customer_email(emails, "cust-01") == "a@example.com"
    assert find_customer_email(emails, "missing") is None
