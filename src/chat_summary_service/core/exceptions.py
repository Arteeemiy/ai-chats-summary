class AppError(Exception):
    """Base application error."""


class ConfigurationError(AppError):
    """Raised when service configuration is invalid."""


class ValidationError(AppError):
    """Raised when payload validation fails at the business layer."""


class LLMError(AppError):
    """Raised when the language model request or response fails."""


class StatusCodeError(LLMError):
    """Raised when an upstream model endpoint returns a bad status code."""
