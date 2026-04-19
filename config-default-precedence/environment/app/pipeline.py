"""Preprocessing helpers for raw user config coming from external sources.

These helpers normalize user-supplied config *before* it reaches the
precedence merge in :mod:`app.merger`. They do not decide precedence;
they just clean up the input so the merger sees well-formed data.
"""

from app.errors import InvalidConfigSource


def normalize_user_config(raw) -> dict:
    """Coerce an externally-supplied config into a plain dict.

    Accepts ``None`` (returns an empty dict), a mapping (returns a shallow
    copy), or raises :class:`InvalidConfigSource` for anything else.
    """
    if raw is None:
        return {}
    if isinstance(raw, dict):
        return dict(raw)
    raise InvalidConfigSource(
        f"expected a dict for user config, got {type(raw).__name__}"
    )


def strip_empty_values(user_config: dict) -> dict:
    """Return a copy of ``user_config`` with ``None`` values removed.

    Empty strings are preserved because some settings legitimately accept
    the empty string (e.g. clearing a label). Only explicit ``None`` is
    considered "not set" by this helper.
    """
    return {k: v for k, v in user_config.items() if v is not None}
