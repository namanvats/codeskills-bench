"""Verifier tests for the cache invalidation task."""

import time

import pytest

from app.cache import TtlCache
from app.errors import UserNotFound
from app.main import build_default_service
from app.service import UserService
from app.store import UserStore


@pytest.fixture
def service():
    return UserService(store=UserStore(), ttl_seconds=60.0)


# ---------------------------------------------------------------------------
# Read-path basic behaviour
# ---------------------------------------------------------------------------


def test_get_profile_returns_stored_row(service):
    assert service.get_profile(1)["name"] == "alice"


def test_get_profile_populates_cache(service):
    assert service.cache_size() == 0
    service.get_profile(1)
    assert service.cache_size() == 1


def test_get_missing_user_raises(service):
    with pytest.raises(UserNotFound):
        service.get_profile(9999)


# ---------------------------------------------------------------------------
# The core bug — writes must invalidate the cached entry
# ---------------------------------------------------------------------------


def test_update_profile_then_read_sees_new_value(service):
    service.get_profile(1)  # prime cache
    service.update_profile(1, {"name": "ALICE"})

    assert service.get_profile(1)["name"] == "ALICE"


def test_update_profile_role_visible_immediately(service):
    service.get_profile(2)  # prime cache
    service.update_profile(2, {"role": "admin"})

    assert service.get_profile(2)["role"] == "admin"


def test_update_profile_does_not_return_stale_old_value(service):
    service.get_profile(1)  # prime cache
    service.update_profile(1, {"name": "NEW"})
    service.update_profile(1, {"name": "NEWER"})

    assert service.get_profile(1)["name"] == "NEWER"


# ---------------------------------------------------------------------------
# Delete must invalidate too
# ---------------------------------------------------------------------------


def test_delete_profile_removes_from_subsequent_reads(service):
    service.get_profile(3)  # prime cache
    service.delete_profile(3)

    with pytest.raises(UserNotFound):
        service.get_profile(3)


# ---------------------------------------------------------------------------
# Invalidation is scoped — other users' cache entries survive
# ---------------------------------------------------------------------------


def test_update_profile_only_invalidates_written_entry(service):
    service.get_profile(1)
    service.get_profile(2)
    service.get_profile(3)
    assert service.cache_size() == 3

    service.update_profile(1, {"name": "NEW"})

    # Only user-1 was invalidated.
    assert service.cache_size() == 2


def test_delete_profile_only_invalidates_deleted_entry(service):
    service.get_profile(1)
    service.get_profile(2)
    service.get_profile(3)

    service.delete_profile(2)

    assert service.cache_size() == 2


# ---------------------------------------------------------------------------
# TTL still works — invalidation must not break time-based expiry
# ---------------------------------------------------------------------------


def test_ttl_expiry_still_works():
    svc = UserService(store=UserStore(), ttl_seconds=0.05)
    svc.get_profile(1)
    assert svc.cache_size() == 1
    time.sleep(0.1)
    # The next get should hit the store again (re-populating cache).
    svc.get_profile(1)


def test_ttl_cache_expires_under_time_progression():
    cache = TtlCache(ttl_seconds=0.05)
    cache.put("k", "v")
    assert cache.get("k") == "v"
    time.sleep(0.1)
    assert cache.get("k") is None


# ---------------------------------------------------------------------------
# Create and cache seeding
# ---------------------------------------------------------------------------


def test_create_profile_seeds_cache(service):
    created = service.create_profile({"id": 99, "name": "new", "role": "viewer"})
    assert created["id"] == 99
    # Read-through must hit cache, no store call needed.
    assert service.get_profile(99)["name"] == "new"


def test_default_service_builds_with_in_memory_store():
    svc = build_default_service(ttl_seconds=60.0)
    assert svc.get_profile(1)["name"] == "alice"
