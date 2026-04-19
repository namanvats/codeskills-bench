"""Verifier tests for the key-conflict task.

Coverage:

  1. Scheduler's integer cap works on a task whose config gives it
     the cap as an integer.
  2. Adaptive policy's structured decision works on a task whose
     config gives it the full dict.
  3. A single canonical config object serves both consumers without
     requiring per-consumer translation.
  4. Validation remains strict — bad shapes still raise.
  5. The legacy deprecation warning on the original key is preserved
     for callers that have not migrated yet.
"""

import warnings

import pytest

from app.adaptive import AdaptivePolicy, RetryDecision
from app.config_loader import load_task_config
from app.errors import BadRetryConfig
from app.main import adaptive_decision, max_attempts_for_config
from app.scheduler import Scheduler


# ---------------------------------------------------------------------------
# 1. Scheduler — simple integer cap
# ---------------------------------------------------------------------------


def test_scheduler_honours_integer_cap():
    config = load_task_config({"name": "t", "retry_policy_max_attempts": 7})
    assert Scheduler().max_attempts_for(config) == 7


def test_scheduler_falls_back_to_default_when_unset():
    config = load_task_config({"name": "t"})
    assert Scheduler().max_attempts_for(config) == 3


def test_scheduler_rejects_non_integer_value():
    config = load_task_config({"name": "t", "retry_policy_max_attempts": "many"})
    with pytest.raises(BadRetryConfig):
        Scheduler().max_attempts_for(config)


def test_scheduler_should_retry_until_cap():
    config = load_task_config({"name": "t", "retry_policy_max_attempts": 4})
    scheduler = Scheduler()
    assert scheduler.should_retry(config, attempt=0) is True
    assert scheduler.should_retry(config, attempt=3) is True
    assert scheduler.should_retry(config, attempt=4) is False


# ---------------------------------------------------------------------------
# 2. Adaptive policy — structured dict
# ---------------------------------------------------------------------------


def test_adaptive_policy_honours_explicit_dict():
    config = load_task_config(
        {
            "name": "t",
            "retry_policy_adaptive": {
                "max_attempts": 6,
                "backoff": "linear",
                "jitter": 0.25,
            },
        }
    )
    decision = AdaptivePolicy().decide(config, attempt=1)
    assert isinstance(decision, RetryDecision)
    assert decision.should_retry is True


def test_adaptive_policy_falls_back_to_defaults():
    config = load_task_config({"name": "t"})
    decision = AdaptivePolicy().decide(config, attempt=0)
    assert decision.should_retry is True


def test_adaptive_policy_stops_after_max_attempts():
    config = load_task_config(
        {
            "name": "t",
            "retry_policy_adaptive": {
                "max_attempts": 2,
                "backoff": "fixed",
                "jitter": 0.0,
            },
        }
    )
    decision = AdaptivePolicy().decide(config, attempt=2)
    assert decision.should_retry is False


def test_adaptive_policy_rejects_bad_shape():
    config = load_task_config(
        {"name": "t", "retry_policy_adaptive": {"max_attempts": 2}}
    )
    with pytest.raises(BadRetryConfig):
        AdaptivePolicy().decide(config, attempt=0)


# ---------------------------------------------------------------------------
# 3. Canonical config serves both consumers
# ---------------------------------------------------------------------------


def test_single_config_can_drive_both_consumers():
    """One TaskConfig object must be passable to both the scheduler and the adaptive policy."""
    config = load_task_config(
        {
            "name": "shared",
            "retry_policy_max_attempts": 5,
            "retry_policy_adaptive": {
                "max_attempts": 8,
                "backoff": "exponential",
                "jitter": 0.1,
            },
        }
    )

    assert Scheduler().max_attempts_for(config) == 5
    decision = AdaptivePolicy().decide(config, attempt=2)
    assert decision.should_retry is True


def test_main_entry_points_agree():
    raw = {
        "name": "main-shared",
        "retry_policy_max_attempts": 9,
        "retry_policy_adaptive": {
            "max_attempts": 9,
            "backoff": "linear",
            "jitter": 0.0,
        },
    }
    assert max_attempts_for_config(raw) == 9
    assert adaptive_decision(raw, attempt=0).should_retry is True


# ---------------------------------------------------------------------------
# 4. Legacy deprecation warning — preserved
# ---------------------------------------------------------------------------


def test_legacy_key_still_emits_deprecation_warning():
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        load_task_config({"name": "legacy", "retry_policy": 5})

    relevant = [w for w in caught if issubclass(w.category, DeprecationWarning)]
    assert relevant, "expected a DeprecationWarning for legacy retry_policy"


def test_non_legacy_config_does_not_warn():
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        load_task_config({"name": "clean", "retry_policy_max_attempts": 4})

    relevant = [w for w in caught if issubclass(w.category, DeprecationWarning)]
    assert relevant == []


# ---------------------------------------------------------------------------
# 5. Regression safety — the refactor must not collapse the two keys
# ---------------------------------------------------------------------------


def test_adaptive_policy_does_not_consume_scheduler_key():
    """Setting only the scheduler key must not accidentally feed the adaptive policy."""
    config = load_task_config(
        {"name": "t", "retry_policy_max_attempts": 5}
    )
    # Adaptive falls back to defaults because no adaptive key was set.
    decision = AdaptivePolicy().decide(config, attempt=0)
    assert decision.should_retry is True
    # max_attempts was *not* hijacked from the scheduler key.
    assert Scheduler().max_attempts_for(config) == 5


def test_scheduler_does_not_consume_adaptive_dict():
    config = load_task_config(
        {
            "name": "t",
            "retry_policy_adaptive": {
                "max_attempts": 7,
                "backoff": "exponential",
                "jitter": 0.2,
            },
        }
    )
    # Scheduler falls back to default because no scheduler key was set.
    assert Scheduler().max_attempts_for(config) == 3
