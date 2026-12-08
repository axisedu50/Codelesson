"""Custom exception hierarchy for Codelesson."""


class CodelessonError(Exception):
    """Base exception for all Codelesson errors."""


class ConfigurationError(CodelessonError):
    """Raised when environment or CLI configuration is invalid."""


class CrawlError(CodelessonError):
    """Raised when fetching local or remote source files fails."""


class LLMError(CodelessonError):
    """Raised when an LLM provider request fails."""


class ResponseParseError(CodelessonError):
    """Raised when structured LLM output fails validation."""


class StageExecutionError(CodelessonError):
    """Raised when a pipeline stage exhausts retries."""
