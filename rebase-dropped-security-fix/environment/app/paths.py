"""Path-handling helpers for the downloader.

This module defines :func:`ensure_safe_dest`, the guard that constrains
a caller-supplied destination to the configured downloads root. The
main :func:`app.downloader.download` entry point is expected to call
it before writing any bytes to disk.
"""

from pathlib import Path

from app.config import DOWNLOADS_ROOT
from app.errors import UnsafeDestination


def ensure_safe_dest(dest: str) -> Path:
    """Resolve ``dest`` relative to the downloads root and reject traversal.

    Returns the absolute :class:`Path` that the caller may write to.
    Raises :class:`UnsafeDestination` when ``dest`` is an absolute path
    outside the root or a relative path that resolves outside the root
    via ``..`` segments.
    """
    root = DOWNLOADS_ROOT.resolve()

    candidate = Path(dest)
    if candidate.is_absolute():
        resolved = candidate.resolve()
    else:
        resolved = (root / candidate).resolve()

    try:
        resolved.relative_to(root)
    except ValueError as exc:
        raise UnsafeDestination(
            f"destination {dest!r} resolves to {resolved!s}, outside {root!s}"
        ) from exc

    return resolved


def join_under_root(*parts: str) -> Path:
    """Convenience join that rejects any segment containing a path separator."""
    for part in parts:
        if "/" in part or "\\" in part:
            raise UnsafeDestination(
                f"path segment {part!r} contains a separator; use nested calls"
            )
    return DOWNLOADS_ROOT.joinpath(*parts)
