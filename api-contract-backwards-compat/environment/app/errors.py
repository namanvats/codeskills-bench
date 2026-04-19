"""Exception types raised by the users endpoint."""


class ApiError(Exception):
    """Base class for API-layer errors."""


class InvalidPayload(ApiError):
    """Raised when the request body does not match a known shape."""


class AmbiguousPayload(ApiError):
    """Raised when a request body mixes old and new shape fields."""


class UserNotFound(ApiError):
    """Raised when the requested user does not exist."""
