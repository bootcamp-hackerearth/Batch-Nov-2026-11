"""Closures and decorators lab: make_multiplier, @log_call, @timed, and @retry."""

from functools import wraps
import time
from typing import Any, Callable


def make_multiplier(factor: float) -> Callable[[float], float]:
    """Return a closure that multiplies its input by a captured factor."""

    def multiply(value: float) -> float:
        return value * factor

    return multiply


def log_call(func: Callable[..., Any]) -> Callable[..., Any]:
    """Log function name, arguments, and return value."""

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        result = func(*args, **kwargs)
        print(f"[LOG] {func.__name__}(args={args}, kwargs={kwargs}) -> {result!r}")
        return result

    return wrapper


def timed(func: Callable[..., Any]) -> Callable[..., Any]:
    """Measure and print execution duration in milliseconds."""

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            elapsed_ms = (time.perf_counter() - start) * 1000.0
            print(f"[TIMED] {func.__name__} took {elapsed_ms:.3f} ms")

    return wrapper


def retry(max_attempts: int = 3) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Retry a function up to max_attempts times when an exception is raised."""

    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_error: Exception | None = None
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as exc:
                    last_error = exc
                    print(f"[RETRY] {func.__name__} attempt {attempt}/{max_attempts} failed: {exc}")
            assert last_error is not None
            raise last_error

        return wrapper

    return decorator


@log_call
@timed
def compute_discount_price(price: float, rate: float = 0.20) -> float:
    """Sample function decorated with @log_call and @timed."""
    return round(price * (1.0 - rate), 2)


_attempt_counter = {"count": 0}


@retry(max_attempts=3)
def flaky_fetch() -> str:
    """Simulated flaky operation that succeeds on the 3rd attempt."""
    _attempt_counter["count"] += 1
    if _attempt_counter["count"] < 3:
        raise ConnectionError("Temporary timeout")
    return "OK"


if __name__ == "__main__":
    times_three = make_multiplier(3)
    print("make_multiplier(3)(14) =", times_three(14))
    compute_discount_price(150.0, rate=0.15)
    print("flaky_fetch() =", flaky_fetch())
