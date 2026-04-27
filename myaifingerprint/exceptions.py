"""Exception hierarchy for MyAIFingerprint SDK."""


class MAIFError(Exception):
    """Base exception for all SDK errors."""

    def __init__(self, message: str, status_code: int | None = None, response: dict | None = None):
        self.message = message
        self.status_code = status_code
        self.response = response or {}
        super().__init__(message)


class AuthenticationError(MAIFError):
    """Invalid or missing API key."""


class RateLimitError(MAIFError):
    """Rate limit exceeded. Upgrade your plan or wait."""

    def __init__(self, message: str, retry_after: int | None = None, **kwargs):
        super().__init__(message, **kwargs)
        self.retry_after = retry_after


class NotFoundError(MAIFError):
    """Entity or resource not found."""


class AuditError(MAIFError):
    """Audit failed to complete."""


class ValidationError(MAIFError):
    """Invalid request parameters."""
