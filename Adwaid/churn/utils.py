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


if __name__ == "__main__":
    @log_step
    def double_val(x: int) -> int:
        return x * 2

    sample_items = ["C001", "C002", "C003", "C004", "C005"]
    gen = iter_batches(sample_items, 2)
    print("First batch :", next(gen))
    print("Second batch:", next(gen))
    print("Remaining batches:", list(gen))
    print("Decorated double_val(5):", double_val(5))