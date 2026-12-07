"""Typed HTTP client for external retail macro signals (RET-CP-05 / S1-T36)."""

import logging
from typing import Any

import requests

from churn.exceptions import ChurnRuleError

logger = logging.getLogger(__name__)


class ExternalSignalsError(ChurnRuleError):
    """Raised when fetching external retail signals fails or times out."""


class ExternalSignalsClient:
    """HTTP client for retrieving external retail macro-economic indicators."""

    def __init__(self, default_timeout: float = 5.0) -> None:
        self.default_timeout = default_timeout

    def fetch_macro_retail_index(
        self,
        endpoint_url: str,
        timeout: float | None = None,
    ) -> dict[str, float | str]:
        """Fetch macro retail index JSON safely with timeout and status validation."""
        effective_timeout = self.default_timeout if timeout is None else timeout
        try:
            response = requests.get(endpoint_url, timeout=effective_timeout)
            response.raise_for_status()
            payload: dict[str, Any] = response.json()
        except requests.Timeout as exc:
            logger.warning("Timeout fetching macro retail index from %s: %s", endpoint_url, exc)
            raise ExternalSignalsError(
                f"Request timed out after {effective_timeout}s for {endpoint_url}"
            ) from exc
        except requests.RequestException as exc:
            logger.warning("HTTP error fetching macro retail index from %s: %s", endpoint_url, exc)
            raise ExternalSignalsError(
                f"Failed to fetch macro retail index from {endpoint_url}: {exc}"
            ) from exc
        except ValueError as exc:
            logger.warning("Invalid JSON payload from %s: %s", endpoint_url, exc)
            raise ExternalSignalsError(
                f"Invalid JSON response from {endpoint_url}: {exc}"
            ) from exc

        result: dict[str, float | str] = {}
        for key, value in payload.items():
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                result[str(key)] = float(value)
            else:
                result[str(key)] = str(value)
        return result
