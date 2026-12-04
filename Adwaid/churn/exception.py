class ChurnPipelineError(Exception):
    """Base exception for RET-CP-05 churn pipeline errors."""


class PipelineConfigError(ChurnPipelineError):
    """Raised when pipeline configuration or thresholds are invalid."""


class LeakageError(ChurnPipelineError):
    """Raised when future data leaks past a snapshot or reference date."""


if __name__ == "__main__":
    sample_errors = [
        ChurnPipelineError("Base pipeline failure"),
        PipelineConfigError("Invalid threshold value"),
        LeakageError("Order date after snapshot date"),
    ]
    for err in sample_errors:
        print(type(err).__name__, "->", err)