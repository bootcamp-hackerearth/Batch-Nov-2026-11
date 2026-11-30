def classify_grade(score: float) -> str:
    if score < 0 or score > 100:
        return "Invalid score (must be 0-100)"
    elif score >= 90:
        return "A"
    elif score >= 80:
        return "B"
    elif score >= 70:
        return "C"
    elif score >= 60:
        return "D"
    else:
        return "F"


if __name__ == "__main__":
    for sample in [95, 84, 73, 61, 45, 105]:
        print(f"Score {sample} -> Grade: {classify_grade(sample)}")
