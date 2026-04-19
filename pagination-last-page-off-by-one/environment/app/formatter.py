"""Render :class:`Page` objects into API-response dicts.

The formatter layer is a thin adapter — it does not perform pagination
arithmetic. If the underlying paginator reports a wrong
``total_pages``, the formatter will surface that wrong value.
"""

from app.models import Page


def format_page(page: Page) -> dict:
    """Return a JSON-serialisable dict representation of ``page``."""
    return {
        "items": list(page.items),
        "page": page.page,
        "per_page": page.per_page,
        "total": page.total,
        "total_pages": page.total_pages,
        "has_more": page.has_more,
    }


def format_page_with_links(page: Page, *, base_url: str) -> dict:
    body = format_page(page)
    body["links"] = {
        "self": f"{base_url}?page={page.page}&per_page={page.per_page}",
    }
    if page.has_more:
        body["links"]["next"] = (
            f"{base_url}?page={page.page + 1}&per_page={page.per_page}"
        )
    if page.page > 1:
        body["links"]["prev"] = (
            f"{base_url}?page={page.page - 1}&per_page={page.per_page}"
        )
    return body
