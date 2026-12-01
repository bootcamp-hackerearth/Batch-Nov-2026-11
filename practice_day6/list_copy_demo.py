"""Demonstrate list operations and reference vs. shallow/deep copy behavior."""

import copy


def run_demo() -> None:
    """Run list operations and copy vs. reference comparisons."""
    scores = [0.82, 0.45, 0.91]
    scores.append(0.67)
    scores.insert(1, 0.55)
    removed = scores.pop()
    print("List after append/insert/pop:", scores, "| popped:", removed)
    print("Sorted copy:", sorted(scores, reverse=True))

    # Reference assignment shares the same underlying list
    ref_alias = scores
    ref_alias[0] = 0.99
    print("Original after ref_alias[0] = 0.99:", scores)

    # Shallow copy creates a new outer list
    shallow = scores.copy()
    shallow[0] = 0.10
    print("Original unchanged after shallow[0] = 0.10:", scores)
    print("Shallow copy:", shallow)

    # Deep copy isolates nested lists as well
    nested = [[1, 2], [3, 4]]
    shallow_nested = nested.copy()
    deep_nested = copy.deepcopy(nested)
    shallow_nested[0].append(99)
    print("Nested after shallow_nested[0].append(99):", nested)
    print("Deep copy remains isolated:", deep_nested)


if __name__ == "__main__":
    run_demo()
