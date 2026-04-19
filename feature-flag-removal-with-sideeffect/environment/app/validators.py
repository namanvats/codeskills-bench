"""Structural validators for incoming export requests.

These helpers do not decide flag behaviour; they only reject requests
that are malformed before any pipeline is invoked.
"""

from app.config import MAX_EXPORT_ROWS
from app.errors import ExportTooLarge, InvalidExportRequest


def ensure_request_is_valid(request) -> None:
    """Raise if ``request`` is missing required attributes."""
    if not hasattr(request, "user_id") or not request.user_id:
        raise InvalidExportRequest("request.user_id is required")
    if not hasattr(request, "kind"):
        raise InvalidExportRequest("request.kind is required")


def ensure_within_row_limit(count: int) -> None:
    """Raise if the requested export would exceed the configured cap."""
    if count > MAX_EXPORT_ROWS:
        raise ExportTooLarge(
            f"requested {count} rows, limit is {MAX_EXPORT_ROWS}"
        )
