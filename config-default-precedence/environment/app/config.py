"""Public entry point for resolving application settings.

The single function :func:`load_settings` composes defaults, environment
variables, and a caller-supplied user config into a final dict, following
the precedence rule ``user_config > env > defaults``.

The actual merge rule lives in :mod:`app.merger`; this module just wires
the three sources together.
"""

from app.defaults import DEFAULTS, get_defaults, read_env_overrides
from app.merger import merge_with_precedence
from app.pipeline import normalize_user_config


def load_settings(user_config: dict | None = None) -> dict:
    """Resolve the final settings dict.

    Precedence (highest wins): user config > environment variables > defaults.

    The public contract of this function:
      * It always returns a new dict; callers may mutate the result freely.
      * It never mutates :data:`DEFAULTS` or anything the caller passes in.
      * Unknown keys in ``user_config`` are preserved in the output (the
        application treats them as extension fields).
    """
    defaults = get_defaults()
    env_overrides = read_env_overrides()
    cleaned_user = normalize_user_config(user_config)
    return merge_with_precedence(defaults, env_overrides, cleaned_user)


__all__ = ["DEFAULTS", "load_settings"]
