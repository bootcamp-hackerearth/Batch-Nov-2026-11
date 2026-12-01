"""Demonstrate set operations on two student-ID lists."""


def compare_student_cohorts(python_ids: list[str], sql_ids: list[str]) -> dict[str, set[str]]:
    """Compute union, intersection, difference, and symmetric difference."""
    python_set = set(python_ids)
    sql_set = set(sql_ids)
    return {
        "all_students": python_set | sql_set,
        "both_courses": python_set & sql_set,
        "only_python": python_set - sql_set,
        "only_one_course": python_set ^ sql_set,
    }


if __name__ == "__main__":
    cohort_a = ["STU-101", "STU-102", "STU-103", "STU-104", "STU-102"]
    cohort_b = ["STU-103", "STU-104", "STU-105", "STU-106"]

    results = compare_student_cohorts(cohort_a, cohort_b)
    for label, ids in results.items():
        print(f"{label}: {sorted(ids)}")
