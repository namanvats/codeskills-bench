"""Built-in default settings and environment-variable readers.

The ``DEFAULTS`` dict below is the source of truth for the set of settings
the application understands. Other modules (``validators``, ``merger``) use
its keys to decide which fields are "known" vs. "extension" fields.

Environment variables are read here into a plain dict. The actual precedence
merge happens in :mod:`app.merger`.
"""

import os
from copy import deepcopy


DEFAULTS: dict = {
    "timeout": 30,
    "retries": 2,
    "mode": "safe",
}


_ENV_KEY_MAP = {
    "timeout": "APP_TIMEOUT",
    "retries": "APP_RETRIES",
    "mode": "APP_MODE",
}


_INT_KEYS = frozenset({"timeout", "retries"})


def get_defaults() -> dict:
    """Return a deep copy of the built-in defaults.

    Callers must never mutate :data:`DEFAULTS` directly — always go through
    this function so repeated calls are isolated from one another.
    """
    return deepcopy(DEFAULTS)


def _coerce(key: str, raw: str):
    if key in _INT_KEYS:
        return int(raw)
    return raw


def read_env_overrides() -> dict:
    """Read ``APP_*`` environment variables into a dict of setting overrides.

    Only keys present in :data:`DEFAULTS` are considered. Unset env variables
    are skipped (they do not appear in the returned dict), so callers can
    distinguish "not set" from "set to default value".
    """
    overrides: dict = {}
    for key, env_name in _ENV_KEY_MAP.items():
        raw = os.getenv(env_name)
        if raw is None:
            continue
        overrides[key] = _coerce(key, raw)
    return overrides
