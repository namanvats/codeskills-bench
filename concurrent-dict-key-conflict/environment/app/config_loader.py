"""Config loader that emits deprecation warnings for legacy shapes.

The loader is the single entry point for turning a raw user-supplied
config dict into a normalised :class:`TaskConfig`. It must keep warning
callers who pass the pre-split ``retry_policy`` key so they know to
update their config.
"""

import warnings
from dataclasses import dataclass, field
from typing import Any, Dict, Optional


LEGACY_KEY = "retry_policy"
LEGACY_DEPRECATION_MESSAGE = (
    "config key 'retry_policy' was split into 'retry_policy_max_attempts' "
    "(int) and 'retry_policy_adaptive' (dict). Update your config."
)


@dataclass
class TaskConfig:
    """Normalised task configuration."""

    name: str
    extras: Dict[str, Any] = field(default_factory=dict)

    def get(self, key: str, default=None):
        return self.extras.get(key, default)


def load_task_config(raw: Dict[str, Any]) -> TaskConfig:
    """Normalise ``raw`` into a :class:`TaskConfig`.

    If the legacy ``retry_policy`` key is present, the loader emits a
    :class:`DeprecationWarning` (but still carries the value through
    so downstream callers can decide what to do). Callers should
    migrate to ``retry_policy_max_attempts`` and/or
    ``retry_policy_adaptive``.
    """
    if not isinstance(raw, dict):
        raise TypeError(f"expected dict, got {type(raw).__name__}")

    name = raw.get("name", "task")
    extras = {k: v for k, v in raw.items() if k != "name"}

    if LEGACY_KEY in extras:
        warnings.warn(LEGACY_DEPRECATION_MESSAGE, DeprecationWarning, stacklevel=2)

    return TaskConfig(name=name, extras=extras)
