"""Exception types raised by the pagination layer."""


class PaginationError(Exception):
    """Base class for pagination-related errors."""


class InvalidPaginationParams(PaginationError):
    """Raised when ``page`` or ``per_page`` have non-positive values."""
