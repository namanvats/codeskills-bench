"""Integration entry point — runs a task through the scheduler + adaptive policy."""

from app.adaptive import AdaptivePolicy, RetryDecision
from app.config_loader import TaskConfig, load_task_config
from app.scheduler import Scheduler


def max_attempts_for_config(raw_config: dict) -> int:
    config = load_task_config(raw_config)
    return Scheduler().max_attempts_for(config)


def adaptive_decision(raw_config: dict, attempt: int) -> RetryDecision:
    config = load_task_config(raw_config)
    return AdaptivePolicy().decide(config, attempt)
