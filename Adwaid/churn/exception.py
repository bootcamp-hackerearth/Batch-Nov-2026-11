class ChurnPipelineError(Exception):
    """Base exception for RET-CP-05 churn pipeline errors."""


class PipelineConfigError(ChurnPipelineError):
    """Raised when pipeline configuration or thresholds are invalid."""


class LeakageError(ChurnPipelineError):
    """Raised when future data leaks past a snapshot or reference date."""