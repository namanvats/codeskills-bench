"""Scheduler that honours a simple per-task integer retry cap.

Introduced by ``feature/per-task-retries``. This module expects the
task config to expose an integer retry policy — the maximum number of
attempts to make before giving up on a task.
"""

from app.config_loader import TaskConfig
from app.defaults import DEFAULT_MAX_ATTEMPTS
from app.validators import ensure_int_in_range


class Scheduler:
    """Trivial scheduler stub used by tests."""

    def __init__(self, default_max_attempts: int = DEFAULT_MAX_ATTEMPTS) -> None:
        self._default = default_max_attempts

    def max_attempts_for(self, config: TaskConfig) -> int:
        """Return the integer attempt cap for ``config``."""
        value = config.get("retry_policy", self._default)
        return ensure_int_in_range(value, low=1, high=50, name="retry_policy")

    def should_retry(self, config: TaskConfig, attempt: int) -> bool:
        return attempt < self.max_attempts_for(config)
