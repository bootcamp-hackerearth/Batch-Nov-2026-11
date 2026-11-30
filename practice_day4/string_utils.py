def is_palindrome(text: str) -> bool:
    cleaned = "".join(ch.lower() for ch in text if ch.isalnum())
    return cleaned == cleaned[::-1]


def word_count(text: str) -> int:
    return len(text.strip().split())


def to_title_case(text: str) -> str:
    return " ".join(word.capitalize() for word in text.strip().split())


if __name__ == "__main__":
    print("Palindrome ('Race car'):", is_palindrome("Race car"))
    print("Word count ('  early churn risk  '):", word_count("  early churn risk  "))
    print("Title case ('high value customer'):", to_title_case("high value customer"))
