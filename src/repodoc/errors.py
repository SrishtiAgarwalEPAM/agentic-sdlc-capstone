"""Safe exception types for repodoc GitHub outcomes."""

from __future__ import annotations


class RepodocError(Exception):
    """Base class for externally visible repodoc failures."""


class RepositoryUnavailableError(RepodocError):
    """Repository metadata is inaccessible or missing."""


class OptionalDataError(RepodocError):
    """An optional GitHub payload is unavailable."""


class RateLimitError(RepodocError):
    """GitHub rate limiting or an explicit retry limit was encountered."""

    def __init__(self, retry_after: str | None = None, reset: str | None = None) -> None:
        super().__init__("GitHub rate limit reached")
        self.retry_after = retry_after
        self.reset = reset


class NetworkError(RepodocError):
    """GitHub could not be reached or did not respond in time."""


class PayloadError(RepodocError):
    """A GitHub response did not contain a valid expected payload."""
