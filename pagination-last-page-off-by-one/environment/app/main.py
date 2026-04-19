"""Integration entry point used by API handlers."""

from typing import Sequence, TypeVar

from app.formatter import format_page
from app.models import PaginationParams
from app.paginator import paginate

T = TypeVar("T")


def paginate_items(items: Sequence[T], params: PaginationParams) -> dict:
    """Paginate ``items`` according to ``params`` and return a response dict."""
    page = paginate(items, page=params.page, per_page=params.per_page)
    return format_page(page)
