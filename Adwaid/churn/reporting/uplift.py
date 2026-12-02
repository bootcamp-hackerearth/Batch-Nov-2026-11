import math


def uplift_with_ci(
    retained_treatment: int,
    n_t: int,
    retained_control: int,
    n_c: int,
    z_score: float = 1.96,
) -> dict[str, float]:
    p_t = retained_treatment / n_t
    p_c = retained_control / n_c
    uplift = p_t - p_c

    p = (retained_treatment + retained_control) / (n_t + n_c)
    se = math.sqrt(p * (1.0 - p) * ((1.0 / n_t) + (1.0 / n_c)))
    margin = z_score * se

    return {
        "p_t": p_t,
        "p_c": p_c,
        "uplift": uplift,
        "se": se,
        "ci_lower": uplift - margin,
        "ci_upper": uplift + margin,
    }


if __name__ == "__main__":
    result = uplift_with_ci(retained_treatment=120, n_t=500, retained_control=90, n_c=500)
    print(result)