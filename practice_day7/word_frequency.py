"""Word-frequency counter for a text file printing the top 10 words."""

import re
from collections import Counter
from pathlib import Path


def top_words(file_path: Path, n: int = 10) -> list[tuple[str, int]]:
    """Return the n most common lowercase words in a text file."""
    text = file_path.read_text(encoding="utf-8").lower()
    words = re.findall(r"[a-z0-9]+", text)
    return Counter(words).most_common(n)


if __name__ == "__main__":
    target = Path(__file__).resolve().parent / "sample_text.txt"
    print(f"Top 10 words in {target.name}:")
    for word, freq in top_words(target, 10):
        print(f"  {word}: {freq}")
