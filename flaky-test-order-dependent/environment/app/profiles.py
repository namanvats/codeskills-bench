"""Profile loading and in-memory caching.

This module provides the public API that application code uses to look
up and update user profiles. The cache here is an *optimization*:
callers should not be able to tell the difference between a cached
read and a fresh read.

The intended contract:

  * ``load_profile(name)`` returns a profile the caller owns. The caller
    may read it, mutate it locally, pass it to helpers — none of that
    should affect any later call to ``load_profile``.
  * ``update_profile(name, changes)`` is the only way to persist a
    change; subsequent ``load_profile`` calls must observe it.
  * ``clear_cache()`` drops the in-memory cache without touching the
    underlying seed definitions.
"""

from typing import Optional

from app.defaults import DEFAULT_PROFILES
from app.errors import ProfileNotFound


_CACHE: dict = {}
_RUNTIME_OVERRIDES: dict = {}


def _compose(name: str) -> dict:
    """Assemble the profile dict from seeds + runtime overrides."""
    if name not in DEFAULT_PROFILES:
        raise ProfileNotFound(f"no profile named {name!r}")
    base = DEFAULT_PROFILES[name]
    overrides = _RUNTIME_OVERRIDES.get(name, {})
    merged = dict(base)
    merged.update(overrides)
    return merged


def load_profile(name: str) -> dict:
    """Return the profile registered under ``name``.

    The returned dict is the caller's to do with as they please — later
    loads must still see the original profile.
    """
    cached = _CACHE.get(name)
    if cached is None:
        cached = _compose(name)
        _CACHE[name] = cached
    return cached


def update_profile(name: str, changes: dict) -> None:
    """Persist ``changes`` so that subsequent loads see them."""
    if name not in DEFAULT_PROFILES:
        raise ProfileNotFound(f"no profile named {name!r}")
    overrides = _RUNTIME_OVERRIDES.setdefault(name, {})
    overrides.update(changes)
    # Drop the cached composition so the next load picks up the change.
    _CACHE.pop(name, None)


def clear_cache() -> None:
    """Drop the in-memory cache. Does not touch runtime overrides."""
    _CACHE.clear()


def reset_overrides() -> None:
    """Remove every runtime override. Exposed for administrative reset."""
    _RUNTIME_OVERRIDES.clear()
    _CACHE.clear()


def cache_size() -> int:
    return len(_CACHE)
