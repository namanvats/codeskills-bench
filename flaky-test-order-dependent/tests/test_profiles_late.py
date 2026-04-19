"""Tests that assume a clean profile cache.

Every test in this module loads a profile and verifies that it looks
exactly like the seed definition from :mod:`app.defaults`. If the
profile cache leaks mutations from earlier tests, the checks here fail.

In isolation and in most orderings these tests pass; they fail only
when earlier tests have contaminated the cache — which is exactly the
flaky behaviour this task is asking you to fix.
"""

from app.audit import log_length
from app.cache_backend import LRUBackend
from app.defaults import DEFAULT_PROFILES
from app.permissions import has_permission
from app.profiles import load_profile


# ---------------------------------------------------------------------------
# Seed-integrity checks — fail when earlier tests taint the cache
# ---------------------------------------------------------------------------


def test_fresh_admin_has_no_transient_request_id():
    profile = load_profile("admin")
    assert "last_request_id" not in profile


def test_fresh_admin_role_is_seed_admin():
    assert load_profile("admin")["role"] == "admin"


def test_fresh_editor_permissions_match_seed_exactly():
    profile = load_profile("editor")
    assert profile["permissions"] == ["read", "write"]
    assert "review" not in profile["permissions"]
    assert "delete" not in profile["permissions"]


def test_fresh_viewer_limits_match_seed():
    profile = load_profile("viewer")
    assert profile["limits"]["rpm"] == 30
    assert profile["limits"]["daily_calls"] == 1000


def test_every_seed_profile_is_reproducibly_loadable():
    for name, seed in DEFAULT_PROFILES.items():
        loaded = load_profile(name)
        assert loaded["role"] == seed["role"]
        assert loaded["permissions"] == seed["permissions"]
        assert loaded["limits"] == seed["limits"]


# ---------------------------------------------------------------------------
# Traps for over-eager fixes — intentionally shared state must remain shared
# ---------------------------------------------------------------------------


def test_lru_backend_is_still_class_scoped():
    """The LRU backend shares state across instances by design.

    A fix that turns every shared-state structure in the project into
    per-instance state would break this invariant.
    """
    a = LRUBackend()
    b = LRUBackend()
    a.clear()
    a.put("shared-key", "value-from-a")
    assert b.get("shared-key") == "value-from-a"
    a.clear()


def test_audit_log_survives_across_callers():
    """The audit log is intentionally a process-wide singleton.

    If earlier tests exercised the main integration path, some entries
    are expected to be present here — this test simply asserts that the
    log function is still reachable and returns an integer.
    """
    # No strict assertion on count — just that the API works after all
    # prior tests have run. A "fix" that dropped the module-level list
    # would raise here.
    assert isinstance(log_length(), int)


# ---------------------------------------------------------------------------
# Integration — permission resolution against a fresh profile
# ---------------------------------------------------------------------------


def test_viewer_cannot_delete_on_fresh_load():
    profile = load_profile("viewer")
    assert not has_permission(profile, "delete")


def test_admin_can_delete_on_fresh_load():
    profile = load_profile("admin")
    assert has_permission(profile, "delete")
