"""File-based user configuration loaders.

This module reads user config from disk and feeds it through the main
precedence merge. It is one of two public entry points that produce a
resolved settings dict (the other is :func:`app.config.load_settings`).

The values produced here are treated as user config: they take precedence
over defaults and environment variables when resolved via :func:`settings_from_file`.
"""

import json
from pathlib import Path

from app.config import load_settings
from app.errors import InvalidConfigSource


def load_from_file(path: str | Path) -> dict:
    """Read a JSON file and return its contents as a user-config dict.

    The returned dict is suitable to pass as the ``user_config`` argument
    of :func:`app.config.load_settings`, where it will be merged with the
    highest precedence among all sources.
    """
    text = Path(path).read_text(encoding="utf-8")
    data = json.loads(text)
    if not isinstance(data, dict):
        raise InvalidConfigSource(
            f"expected a JSON object at {path!r}, got {type(data).__name__}"
        )
    return data


def settings_from_file(path: str | Path) -> dict:
    """Convenience: load user config from disk and return resolved settings.

    Equivalent to ``load_settings(load_from_file(path))``.
    """
    user_config = load_from_file(path)
    return load_settings(user_config)


def merge_user_configs(*configs: dict) -> dict:
    """Merge multiple user-config dicts in left-to-right precedence.

    Later dicts win on key conflicts. Useful when combining a base
    profile file with a deployment-specific overlay file before passing
    the result to :func:`app.config.load_settings`.
    """
    merged: dict = {}
    for cfg in configs:
        if cfg:
            merged.update(cfg)
    return merged
