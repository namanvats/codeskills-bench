"""Environment-variable name normalization helpers.

This module deals purely with *name translation* between internal setting
keys (``timeout``, ``mode``) and the operating-system variable names used
at process start-up (``APP_TIMEOUT``, ``APP_MODE``). It does NOT decide
precedence — see :mod:`app.merger` for that.

The functions here are used by :mod:`app.defaults` to build the env
override dict, and by :mod:`app.main` for diagnostic dumps.
"""

import os

ENV_PREFIX = "APP_"


def setting_to_env_name(key: str) -> str:
    """Convert an internal setting key to its ``APP_*`` env var name.

    Dots and dashes are folded into underscores, and the result is
    uppercased. Double underscores are preserved.
    """
    normalized = key.strip().replace(".", "__").replace("-", "_").upper()
    return f"{ENV_PREFIX}{normalized}"


def env_name_to_setting(name: str) -> str:
    """Inverse of :func:`setting_to_env_name`.

    Strips the ``APP_`` prefix, lowercases the remainder, and converts
    double underscores back into dots.
    """
    if not name.startswith(ENV_PREFIX):
        raise ValueError(f"not an app env var: {name!r}")
    tail = name[len(ENV_PREFIX):]
    return tail.lower().replace("__", ".")


def iter_app_env() -> dict:
    """Return all ``APP_*`` env vars mapped back to their internal keys."""
    found: dict = {}
    for raw_name, raw_value in os.environ.items():
        if not raw_name.startswith(ENV_PREFIX):
            continue
        try:
            internal = env_name_to_setting(raw_name)
        except ValueError:
            continue
        found[internal] = raw_value
    return found


def describe_env() -> str:
    """Return a human-readable dump of ``APP_*`` env vars for diagnostics."""
    entries = iter_app_env()
    if not entries:
        return "no APP_* environment variables set"
    lines = [f"{key}={value}" for key, value in sorted(entries.items())]
    return "\n".join(lines)
