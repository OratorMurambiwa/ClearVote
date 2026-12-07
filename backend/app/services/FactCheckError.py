"""Provider failures that the analysis pipeline can handle without URL logging."""

from typing import Literal

FailureReason = Literal[
    "not_configured", "authentication", "rate_limit", "timeout", "malformed", "unavailable",
]


class FactCheckError(Exception):
    """A sanitized failure with a stable reason for callers."""

    def __init__(self, reason: FailureReason, message: str):
        super().__init__(message)
        self.reason = reason
