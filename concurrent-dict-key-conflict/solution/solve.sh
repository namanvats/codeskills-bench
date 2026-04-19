#!/bin/bash
set -e

python - <<'PY'
from pathlib import Path

# Scheduler: read the namespaced key instead of the collided one.
Path("/app/app/scheduler.py").write_text('''"""Scheduler that honours a simple per-task integer retry cap."""

from app.config_loader import TaskConfig
from app.defaults import DEFAULT_MAX_ATTEMPTS
from app.validators import ensure_int_in_range


class Scheduler:
    def __init__(self, default_max_attempts: int = DEFAULT_MAX_ATTEMPTS) -> None:
        self._default = default_max_attempts

    def max_attempts_for(self, config: TaskConfig) -> int:
        value = config.get("retry_policy_max_attempts", self._default)
        return ensure_int_in_range(value, low=1, high=50, name="retry_policy_max_attempts")

    def should_retry(self, config: TaskConfig, attempt: int) -> bool:
        return attempt < self.max_attempts_for(config)
''')


# Adaptive: read the namespaced adaptive key instead of the collided one.
Path("/app/app/adaptive.py").write_text('''"""Adaptive retry policy reading its own namespaced key."""

from dataclasses import dataclass

from app.config_loader import TaskConfig
from app.defaults import DEFAULT_ADAPTIVE_POLICY
from app.validators import ensure_adaptive_policy


@dataclass
class RetryDecision:
    attempt: int
    should_retry: bool
    wait_seconds: float


class AdaptivePolicy:
    def __init__(self) -> None:
        self._defaults = dict(DEFAULT_ADAPTIVE_POLICY)

    def _resolve_policy(self, config: TaskConfig) -> dict:
        raw = config.get("retry_policy_adaptive", self._defaults)
        return ensure_adaptive_policy(raw)

    def decide(self, config: TaskConfig, attempt: int) -> RetryDecision:
        policy = self._resolve_policy(config)
        max_attempts = int(policy["max_attempts"])
        backoff = policy["backoff"]
        jitter = float(policy["jitter"])

        if attempt >= max_attempts:
            return RetryDecision(attempt=attempt, should_retry=False, wait_seconds=0.0)

        base = 1.0
        if backoff == "exponential":
            base = 2 ** attempt
        elif backoff == "linear":
            base = float(attempt + 1)
        elif backoff == "fixed":
            base = 1.0
        return RetryDecision(
            attempt=attempt,
            should_retry=True,
            wait_seconds=base * (1.0 + jitter),
        )
''')
PY
