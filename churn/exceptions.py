"""Custom domain exceptions for RET-CP-05 business rules (S1-T33)."""


class ChurnRuleError(Exception):
    """Base exception for RET-CP-05 business rule violations."""


class ChurnDefinitionError(ChurnRuleError):
    """Raised on Rule R-01 churn-definition or eligibility threshold violations."""


class DataLeakageError(ChurnRuleError):
    """Raised on Rule R-02 when feature/event data extends past snapshot date D."""


class ModelPromotionError(ChurnRuleError):
    """Raised on Rule R-03 when ML top-decile precision lift is < 10% over baseline."""


class GuardrailExceededError(ChurnRuleError):
    """Raised on Rule R-06 when campaign offer cost exceeds 8% of expected value saved."""
