"""Count characters using collections.Counter."""

from collections import Counter


def count_characters(text: str) -> Counter[str]:
    """Return character frequencies ignoring whitespace."""
    cleaned = "".join(ch.lower() for ch in text if not ch.isspace())
    return Counter(cleaned)


if __name__ == "__main__":
    sample = "Retention Capstone Project"
    counts = count_characters(sample)
    print("Character counts:", dict(counts))
    print("Top 5 characters:", counts.most_common(5))
