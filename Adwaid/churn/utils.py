from collections.abc import Iterator, Sequence
from functools import wraps
from typing import Callable, TypeVar

F = TypeVar("F", bound=Callable)


def log_step(func: F) -> F:
    @wraps(func)
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)

    return wrapper  # type: ignore[return-value]


def iter_batches(items: Sequence, batch_size: int) -> Iterator[list]:
    if batch_size <= 0:
        raise ValueError("batch_size must be positive")
    for idx in range(0, len(items), batch_size):
        yield list(items[idx : idx + batch_size])