"""Adaptive retry policy that reads a structured config object.

Introduced by ``feature/adaptive-retries``. Expects the task config to
expose a dict under the same key the scheduler uses — with fields
``max_attempts``, ``backoff``, and ``jitter``.
"""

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
    """Evaluates retry decisions for an adaptive configuration."""

    def __init__(self) -> None:
        self._defaults = dict(DEFAULT_ADAPTIVE_POLICY)

    def _resolve_policy(self, config: TaskConfig) -> dict:
        raw = config.get("retry_policy", self._defaults)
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
