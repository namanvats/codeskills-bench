"""Verifier tests for the datetime.utcnow deprecation task.

DeprecationWarnings are turned into errors via the pytest filterwarnings
marker below. Any remaining ``datetime.utcnow()`` call fails the suite.
"""

import warnings
from datetime import datetime, timedelta, timezone

import pytest

from app import audit, local_offset
from app.audit import record_event, reset, snapshot
from app.local_offset import REFERENCE, hours_since_reference
from app.main import do_work
from app.reports import current_report_window
from app.tokens import is_expired, issue_token


pytestmark = pytest.mark.filterwarnings("error::DeprecationWarning")


@pytest.fixture(autouse=True)
def _reset_audit():
    reset()
    yield
    reset()


# ---------------------------------------------------------------------------
# Audit log — any call to the deprecated API crashes under filterwarnings
# ---------------------------------------------------------------------------


def test_record_event_does_not_trigger_deprecation():
    event = record_event("signup")
    assert event.name == "signup"
    assert isinstance(event.at, datetime)


def test_event_timestamp_is_recent():
    before = datetime.now(timezone.utc).replace(tzinfo=None)
    event = record_event("signup")
    after = datetime.now(timezone.utc).replace(tzinfo=None)
    assert before - timedelta(seconds=1) <= event.at <= after + timedelta(seconds=1)


def test_multiple_events_are_time_ordered():
    record_event("a")
    record_event("b")
    record_event("c")
    log = snapshot()
    assert [e.name for e in log] == ["a", "b", "c"]
    assert log[0].at <= log[1].at <= log[2].at


# ---------------------------------------------------------------------------
# Tokens
# ---------------------------------------------------------------------------


def test_issue_token_does_not_trigger_deprecation():
    token = issue_token("abc")
    assert token.value == "abc"
    assert isinstance(token.issued_at, datetime)


def test_fresh_token_is_not_expired():
    token = issue_token("abc", ttl_seconds=120)
    assert is_expired(token) is False


def test_token_with_zero_ttl_is_expired_immediately():
    token = issue_token("abc", ttl_seconds=0)
    assert is_expired(token) is True


# ---------------------------------------------------------------------------
# Report window
# ---------------------------------------------------------------------------


def test_report_window_has_one_hour_span():
    start, end = current_report_window()
    assert isinstance(start, datetime)
    assert isinstance(end, datetime)
    assert (end - start) == timedelta(hours=1)


def test_report_window_is_naive():
    start, end = current_report_window()
    assert start.tzinfo is None
    assert end.tzinfo is None


# ---------------------------------------------------------------------------
# Local offset — REFERENCE must stay naive; subtraction must work
# ---------------------------------------------------------------------------


def test_reference_is_naive():
    assert REFERENCE.tzinfo is None


def test_hours_since_reference_returns_float():
    result = hours_since_reference()
    assert isinstance(result, float)
    assert result >= 0


def test_naive_reference_supports_naive_subtraction():
    other_naive = datetime.now(timezone.utc).replace(tzinfo=None)
    delta = other_naive - REFERENCE
    assert isinstance(delta, timedelta)


# ---------------------------------------------------------------------------
# Integration
# ---------------------------------------------------------------------------


def test_do_work_returns_all_fields():
    result = do_work("op")
    assert result["event"].name == "op"
    assert result["token"].value == "tok-abc"
    start, end = result["window"]
    assert isinstance(start, datetime) and isinstance(end, datetime)
    assert isinstance(result["elapsed_hours"], float)
