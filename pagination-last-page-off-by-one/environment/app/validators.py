"""Validators for pagination parameters."""

from app.errors import InvalidPaginationParams


def validate_pagination_params(page: int, per_page: int) -> None:
    """Raise if ``page`` or ``per_page`` is not a positive integer."""
    if not isinstance(page, int) or page < 1:
        raise InvalidPaginationParams(f"page must be a positive int, got {page!r}")
    if not isinstance(per_page, int) or per_page < 1:
        raise InvalidPaginationParams(
            f"per_page must be a positive int, got {per_page!r}"
        )


def clamp_per_page(per_page: int, *, maximum: int = 200) -> int:
    """Clamp ``per_page`` to an upper bound used by several API endpoints."""
    if per_page < 1:
        return 1
    return min(per_page, maximum)
