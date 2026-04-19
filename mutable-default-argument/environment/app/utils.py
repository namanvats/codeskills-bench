"""Small helper utilities shared across the notification package."""

from typing import Any, Callable, Iterable


def dedupe_preserve_order(items: Iterable[Any]) -> list:
    """Return a list of items with duplicates removed, preserving order."""
    seen: set = set()
    out: list = []
    for item in items:
        key = id(item) if not _is_hashable(item) else item
        if key in seen:
            continue
        seen.add(key)
        out.append(item)
    return out


def _is_hashable(value: Any) -> bool:
    try:
        hash(value)
    except TypeError:
        return False
    return True


def invoke_safely(fn: Callable[..., Any], *args, **kwargs) -> Any:
    """Call ``fn`` and swallow any exception, returning ``None`` on failure.

    Used by the dispatch path so that a single misbehaving subscriber
    does not abort delivery to the rest of the group.
    """
    try:
        return fn(*args, **kwargs)
    except Exception:
        return None
