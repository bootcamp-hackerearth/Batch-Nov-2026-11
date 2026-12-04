def evaluate_promotion(
    model_precision: float,
    baseline_precision: float,
    required_lift: float = 1.10,
) -> dict:

    if not 0 <= model_precision <= 1:
        raise ValueError("Model precision must be between 0 and 1.")

    if not 0 <= baseline_precision <= 1:
        raise ValueError("Baseline precision must be between 0 and 1.")

    if required_lift < 1:
        raise ValueError("Required lift must be at least 1.0.")

    if baseline_precision == 0:
        return {
            "required_precision": 0.0,
            "promotion_lift": None,
            "promoted": False,
        }

    required_precision = baseline_precision * required_lift

    promotion_lift = model_precision / baseline_precision

    promoted = model_precision >= required_precision

    return {
        "required_precision": required_precision,
        "promotion_lift": promotion_lift,
        "promoted": promoted,
    }
