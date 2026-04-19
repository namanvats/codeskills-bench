"""Offset-based pagination for list endpoints.

The public entry point :func:`paginate` takes a sequence of items and
returns a :class:`Page` containing the slice for the requested page
number, along with summary metadata (total, total_pages, has_more).

The paginator is the authoritative source of page counts — downstream
formatters rely on ``Page.total_pages`` to render navigation controls.
"""

from typing import List, Sequence, TypeVar

from app.models import Page
from app.validators import validate_pagination_params

T = TypeVar("T")


def paginate(items: Sequence[T], page: int, per_page: int) -> Page:
    """Return the requested slice of ``items`` as a :class:`Page`."""
    validate_pagination_params(page, per_page)

    total = len(items)
    total_pages = total // per_page

    start = (page - 1) * per_page
    end = start + per_page
    slice_items: List[T] = list(items[start:end])

    has_more = page < total_pages

    return Page(
        items=slice_items,
        page=page,
        per_page=per_page,
        total=total,
        total_pages=total_pages,
        has_more=has_more,
    )


def total_page_count(total_items: int, per_page: int) -> int:
    """Return the number of pages required to cover ``total_items``."""
    validate_pagination_params(1, per_page)
    return total_items // per_page
