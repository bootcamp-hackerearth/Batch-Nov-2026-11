"""Ten list, dict, and set comprehension exercises (W1D5 S1-T14)."""

scores = [
    ("CUST-01", 0.82),
    ("CUST-02", 0.34),
    ("CUST-03", 0.71),
    ("CUST-04", 0.65),
    ("CUST-05", 0.19),
]

# 1. Squares of 1..10
ex1_squares = [n * n for n in range(1, 11)]

# 2. Even numbers from 1..20
ex2_evens = [n for n in range(1, 21) if n % 2 == 0]

# 3. Uppercase customer IDs
ex3_upper_ids = [cid.upper() for cid, _ in scores]

# 4. High-risk customer IDs (score >= 0.65)
ex4_high_risk = [cid for cid, prob in scores if prob >= 0.65]

# 5. Risk tier labels via conditional expression
ex5_tiers = [f"{cid}:HIGH" if prob >= 0.65 else f"{cid}:LOW" for cid, prob in scores]

# 6. Dict mapping customer_id -> churn_probability
ex6_score_map = {cid: prob for cid, prob in scores}

# 7. Dict of only high-risk customers rounded to percentage
ex7_high_risk_pct = {cid: round(prob * 100, 1) for cid, prob in scores if prob >= 0.65}

# 8. Unique lowercase categories (Set comprehension)
raw_tags = ["Email", "SMS", "email", "Push", "SMS"]
ex8_unique_tags = {tag.lower() for tag in raw_tags}

# 9. Flatten a 2D matrix into a 1D list
matrix = [[1, 2, 3], [4, 5, 6]]
ex9_flat = [val for row in matrix for val in row]

# 10. Word lengths for words longer than 4 characters
words = ["churn", "retention", "ai", "cohort", "lift"]
ex10_long_word_lens = {w: len(w) for w in words if len(w) > 4}

if __name__ == "__main__":
    for idx, res in enumerate(
        [
            ex1_squares,
            ex2_evens,
            ex3_upper_ids,
            ex4_high_risk,
            ex5_tiers,
            ex6_score_map,
            ex7_high_risk_pct,
            sorted(ex8_unique_tags),
            ex9_flat,
            ex10_long_word_lens,
        ],
        start=1,
    ):
        print(f"Ex {idx:02d}: {res}")
