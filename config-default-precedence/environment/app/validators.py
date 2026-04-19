"""Lightweight type validation for merged settings.

The main precedence merge in :mod:`app.merger` calls :func:`validate_types`
on its final result to catch gross type mismatches (for example an env var
that failed to coerce, or a user-supplied string where an int is expected).

Validation does NOT reorder, filter, or otherwise change precedence — it
only raises on bad types.
"""

from app.defaults import DEFAULTS
from app.errors import ConfigError


_EXPECTED_TYPES: dict = {
    "timeout": int,
    "retries": int,
    "mode": str,
}


def validate_types(settings: dict) -> None:
    """Raise :class:`ConfigError` if any known key has the wrong type.

    Unknown keys (not in :data:`DEFAULTS`) are ignored — they are assumed
    to be extension fields supplied by the caller and are left untouched.
    """
    for key, expected in _EXPECTED_TYPES.items():
        if key not in settings:
            continue
        value = settings[key]
        if not isinstance(value, expected):
            raise ConfigError(
                f"setting {key!r} has wrong type: expected {expected.__name__}, "
                f"got {type(value).__name__}"
            )


def known_keys() -> set:
    """Return the set of keys recognised by the application."""
    return set(DEFAULTS.keys())
