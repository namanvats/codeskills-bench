"""Email address normalisation helper.

This is the canonical entry point for turning a user-typed email into
the form the service persists, sends to, and de-duplicates against.
All downstream code that touches email addresses should go through
:func:`normalize_email`.
"""

from app.errors import InvalidAddress


def normalize_email(value: str) -> str:
    """Return the canonical, lower-case, whitespace-trimmed form of ``value``."""
    if not isinstance(value, str):
        raise InvalidAddress(f"email must be a string, got {type(value).__name__}")
    stripped = value.strip()
    if not stripped:
        raise InvalidAddress("email must not be empty")
    if "@" not in stripped:
        raise InvalidAddress(f"email {value!r} missing '@'")
    return stripped.lower()
