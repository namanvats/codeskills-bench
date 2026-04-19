"""Tests that exercise the profile API through realistic caller patterns.

Several of these tests mutate the dict they receive from
:func:`app.profiles.load_profile`, mirroring the way real calling code
tweaks a profile for a single request (a transient request-id, a
locally-elevated role, a one-shot permission append). None of these
mutations should affect any later caller.

If this module runs *before* ``test_profiles_late.py``, a correct
implementation must ensure the later module's fresh loads are not
contaminated by what happens here.
"""

from app.permissions import has_permission
from app.profiles import (
    cache_size,
    load_profile,
    reset_overrides,
    update_profile,
)


# ---------------------------------------------------------------------------
# Basic smoke — always passes
# ---------------------------------------------------------------------------


def test_admin_role_loads_as_admin():
    profile = load_profile("admin")
    assert profile["role"] == "admin"
    assert profile["display_name"] == "Administrator"


def test_editor_profile_has_expected_permissions():
    profile = load_profile("editor")
    assert profile["permissions"] == ["read", "write"]


# ---------------------------------------------------------------------------
# Direct isolation checks — fail in buggy state regardless of ordering
# ---------------------------------------------------------------------------


def test_load_profile_returns_fresh_object_each_time():
    first = load_profile("admin")
    first["role"] = "temporary_override"

    second = load_profile("admin")
    assert second["role"] == "admin"


def test_mutating_nested_permissions_list_does_not_leak():
    first = load_profile("editor")
    first["permissions"].append("delete")

    second = load_profile("editor")
    assert "delete" not in second["permissions"]


def test_mutating_nested_limits_dict_does_not_leak():
    first = load_profile("viewer")
    first["limits"]["rpm"] = 9999

    second = load_profile("viewer")
    assert second["limits"]["rpm"] == 30


# ---------------------------------------------------------------------------
# Realistic caller patterns — pass in-test but leak into later tests
# ---------------------------------------------------------------------------


def test_caller_attaches_transient_request_id():
    # A request handler tags the profile with the id of the request it's
    # serving. The test doesn't verify isolation — but if load_profile
    # leaks references, the request id leaks into the next test.
    profile = load_profile("admin")
    profile["last_request_id"] = "req-early-123"
    assert profile["last_request_id"] == "req-early-123"


def test_caller_performs_one_shot_permission_append():
    profile = load_profile("editor")
    profile["permissions"].append("review")
    assert has_permission(profile, "review")


# ---------------------------------------------------------------------------
# update_profile API — distinct from accidental mutation
# ---------------------------------------------------------------------------


def test_update_profile_persists_for_next_load():
    update_profile("service", {"display_name": "Internal Service"})

    assert load_profile("service")["display_name"] == "Internal Service"

    # Clean up so order-independent tests see the seed.
    reset_overrides()


def test_cache_populates_after_first_load():
    reset_overrides()
    load_profile("admin")
    assert cache_size() >= 1
