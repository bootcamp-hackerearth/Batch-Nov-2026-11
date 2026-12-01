"""Demonstration of local, global, and nonlocal scopes (W1D5 S1-T14)."""

GLOBAL_CALL_COUNT = 0


def track_global_calls() -> int:
    """Increment and return a module-level counter using `global`."""
    global GLOBAL_CALL_COUNT
    GLOBAL_CALL_COUNT += 1
    return GLOBAL_CALL_COUNT


def make_batch_counter(prefix: str):
    """Return a closure that tracks per-batch items using `nonlocal`."""
    local_count = 0

    def next_id() -> str:
        nonlocal local_count
        local_count += 1
        track_global_calls()
        return f"{prefix}-{local_count:03d}"

    return next_id


if __name__ == "__main__":
    gen_a = make_batch_counter("CAMP")
    gen_b = make_batch_counter("OFFER")
    print(gen_a(), gen_a(), gen_b())
    print("Total global calls:", GLOBAL_CALL_COUNT)
