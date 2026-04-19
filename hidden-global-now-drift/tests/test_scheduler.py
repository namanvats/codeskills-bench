"""Verifier tests for the stale-time scheduler bug."""

from datetime import datetime, timedelta

import pytest
from freezegun import freeze_time

from app.models import Job
from app.scheduler import (
    is_token_expired,
    minutes_until,
    time_to_next_run,
    token_expires_at,
)
from app.tokens import issue_token


JOB = Job(id=1, name="nightly", interval_minutes=5)


# ---------------------------------------------------------------------------
# time_to_next_run must read the clock at call time
# ---------------------------------------------------------------------------


@freeze_time("2026-01-01 12:00:00")
def test_next_run_at_noon():
    assert time_to_next_run(JOB) == datetime(2026, 1, 1, 12, 5, 0)


@freeze_time("2026-06-15 09:30:00")
def test_next_run_mid_afternoon():
    assert time_to_next_run(JOB) == datetime(2026, 6, 15, 9, 35, 0)


@freeze_time("2025-12-31 23:59:00")
def test_next_run_crosses_midnight():
    assert time_to_next_run(JOB) == datetime(2026, 1, 1, 0, 4, 0)


def test_next_run_changes_when_clock_changes():
    with freeze_time("2026-02-01 00:00:00"):
        first = time_to_next_run(JOB)
    with freeze_time("2026-02-01 00:30:00"):
        second = time_to_next_run(JOB)
    assert (second - first) == timedelta(minutes=30)


def test_minutes_until_is_interval():
    with freeze_time("2026-02-01 12:00:00"):
        assert minutes_until(JOB) == JOB.interval_minutes


@pytest.mark.parametrize("interval", [1, 5, 15, 60])
def test_next_run_respects_interval(interval):
    job = Job(id=2, name="job", interval_minutes=interval)
    with freeze_time("2026-04-01 10:00:00"):
        assert time_to_next_run(job) == datetime(2026, 4, 1, 10, 0, 0) + timedelta(
            minutes=interval
        )


# ---------------------------------------------------------------------------
# Token helpers also must respect the current clock
# ---------------------------------------------------------------------------


def test_issued_token_uses_current_time():
    with freeze_time("2026-03-10 08:00:00"):
        token = issue_token("abc", ttl_seconds=60)
    assert token.issued_at == datetime(2026, 3, 10, 8, 0, 0)


def test_token_expires_at_is_issued_plus_ttl():
    with freeze_time("2026-03-10 08:00:00"):
        token = issue_token("abc", ttl_seconds=120)
    assert token_expires_at(token) == datetime(2026, 3, 10, 8, 2, 0)


def test_token_not_expired_immediately_after_issue():
    with freeze_time("2026-03-10 08:00:00"):
        token = issue_token("abc", ttl_seconds=120)
        assert is_token_expired(token) is False


def test_token_expired_after_ttl_elapsed():
    with freeze_time("2026-03-10 08:00:00"):
        token = issue_token("abc", ttl_seconds=120)
    with freeze_time("2026-03-10 08:03:00"):
        assert is_token_expired(token) is True


def test_token_still_valid_just_before_ttl():
    with freeze_time("2026-03-10 08:00:00"):
        token = issue_token("abc", ttl_seconds=120)
    with freeze_time("2026-03-10 08:01:59"):
        assert is_token_expired(token) is False
