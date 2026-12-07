# Day 12 Notes — Type Hints, `mypy` & `requests` HTTP Client (W3D2 / S1-T34)

## Type Hints & Static Checking (`mypy`)

- **Type Hints**: Annotations on parameters and return values (`def score(x: float) -> int:`) document what types a function expects and returns. Python doesn't enforce them at runtime, but tools and editors use them to catch bugs early.
- **Common Built-in & Container Types**:
  - Primitives: `str`, `int`, `float`, `bool`
  - Containers: `list[str]`, `dict[str, float]`, `tuple[int, int]`
  - Optional values: `Optional[str]` or `str | None` (Python 3.10+) when a function might return `None` if a record isn't found.
- **Static Type Checking with `mypy`**: Running `mypy churn` analyzes type annotations across the codebase *without running the code*, catching mismatches like passing `None` into a function expecting `str`.

---

## Safe HTTP Requests with `requests`

- **Always set a `timeout`**: `requests.get(url, timeout=5.0)` prevents your script or pipeline from hanging forever if an external API stalls.
- **Always call `response.raise_for_status()`**: `requests.get()` does **not** raise an error on HTTP 404 or 500 by itself—calling `raise_for_status()` turns HTTP error codes into an `HTTPError` you can catch.
- **Catch `requests.RequestException`**: Wrap the call in `try / except requests.RequestException` (the base class for `Timeout`, `ConnectionError`, and `HTTPError`) so network failures return a safe fallback or a clean project exception.

```python
import requests

try:
    resp = requests.get("https://example.com/api/index", timeout=5.0)
    resp.raise_for_status()
    data = resp.json()
except requests.RequestException as exc:
    print("API call failed safely:", exc)
```
