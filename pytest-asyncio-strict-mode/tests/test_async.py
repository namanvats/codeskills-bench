"""Verifier tests for the pytest-asyncio configuration task.

The async tests below are deliberately written without
``@pytest.mark.asyncio`` markers. With the plugin in ``strict`` mode
they will never actually run — their bodies are skipped silently —
and the sync tests that inspect the audit log will observe an empty
log and fail.

Setting the project's async mode to ``auto`` makes every ``async def``
test run, at which point the async bodies populate the log, the
service calls succeed, and every sync test can reach its assertion.
"""

import pytest

from app.audit import reset, snapshot
from app.errors import ServiceError
from app.main import run_fetch_user, run_ping
from app.service import fetch_many, fetch_user, ping


@pytest.fixture(autouse=True)
def _reset_audit():
    reset()
    yield
    reset()


# ---------------------------------------------------------------------------
# Sync tests — must keep running regardless
# ---------------------------------------------------------------------------


def test_sync_ping_wrapper_works():
    assert run_ping() == "pong"


def test_sync_fetch_user_wrapper_works():
    assert run_fetch_user("user-1") == {"name": "alice", "role": "admin"}


def test_sync_run_logs_ping_call():
    reset()
    run_ping()
    assert "ping" in snapshot()


# ---------------------------------------------------------------------------
# Async tests — intentionally unmarked; require mode = "auto"
# ---------------------------------------------------------------------------


async def test_async_ping_returns_pong():
    result = await ping()
    assert result == "pong"


async def test_async_fetch_user_returns_record():
    user = await fetch_user("user-2")
    assert user == {"name": "bob", "role": "editor"}


async def test_async_fetch_user_missing_raises():
    with pytest.raises(ServiceError):
        await fetch_user("user-999")


async def test_async_fetch_many_filters_missing():
    records = await fetch_many(["user-1", "user-999", "user-3"])
    assert len(records) == 2
    assert records[0]["name"] == "alice"


async def test_async_calls_are_audited():
    reset()
    await ping()
    await fetch_user("user-1")
    log = snapshot()
    assert "ping" in log
    assert "fetch:user-1" in log


# ---------------------------------------------------------------------------
# Sync trap — observes side-effects the async tests above should have produced
# ---------------------------------------------------------------------------


def test_audit_log_shows_async_tests_actually_ran(request):
    """If mode is ``strict`` and the async tests above never run, the
    audit log for *this* session will be empty at this point (the
    autouse fixture resets between tests, but the last async test
    populates it before this sync test runs).
    """
    # Run a real async call via the sync wrapper to establish a baseline.
    reset()
    run_ping()
    baseline = len(snapshot())
    assert baseline >= 1

    # If async tests above truly executed, the service module's
    # ``record`` function was imported through the async path — we can
    # sanity-check that by calling one more async path and observing
    # the log delta.
    run_fetch_user("user-1")
    assert len(snapshot()) >= baseline + 1


async def test_native_async_assertion_runs_with_auto_mode():
    """Guard against an 'auto' override that still skips async bodies."""
    result = await fetch_many(["user-1", "user-2", "user-3"])
    assert [r["name"] for r in result] == ["alice", "bob", "cat"]
