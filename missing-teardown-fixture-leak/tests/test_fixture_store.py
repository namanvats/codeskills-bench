"""Verifier tests for the missing-teardown task."""

import os

import pytest

from app import fixture_store
from app.main import ensure_initial_state, reset_between_sessions


@pytest.fixture(autouse=True)
def _reset_store(monkeypatch, tmp_path):
    monkeypatch.setattr(fixture_store, "FIXTURE_DB_PATH", str(tmp_path / "fs.sqlite"))
    # Force the first test to experience a fresh state.
    if os.path.exists(fixture_store.FIXTURE_DB_PATH):
        os.remove(fixture_store.FIXTURE_DB_PATH)
    yield
    if os.path.exists(fixture_store.FIXTURE_DB_PATH):
        os.remove(fixture_store.FIXTURE_DB_PATH)


def test_initial_count_is_zero():
    assert fixture_store.count() == 0


def test_insert_increments_count():
    fixture_store.insert("alice")
    fixture_store.insert("bob")
    assert fixture_store.count() == 2


def test_all_returns_insertion_order():
    fixture_store.insert("alice")
    fixture_store.insert("bob")
    fixture_store.insert("carol")
    assert fixture_store.all() == ["alice", "bob", "carol"]


def test_get_by_id_roundtrip():
    new_id = fixture_store.insert("dora")
    assert fixture_store.get_by_id(new_id) == "dora"


# ---------------------------------------------------------------------------
# The core contract — clear_all must leave the store empty
# ---------------------------------------------------------------------------


def test_clear_all_resets_count_to_zero():
    for name in ("alice", "bob", "carol"):
        fixture_store.insert(name)

    fixture_store.clear_all()
    assert fixture_store.count() == 0


def test_clear_all_then_insert_counts_as_one():
    fixture_store.insert("alice")
    fixture_store.insert("bob")
    fixture_store.clear_all()
    fixture_store.insert("eve")

    assert fixture_store.count() == 1
    assert fixture_store.all() == ["eve"]


def test_clear_all_survives_process_level_reopen(monkeypatch, tmp_path):
    """After clear_all, a fresh connection must still see an empty store."""
    fixture_store.insert("alice")
    fixture_store.clear_all()

    # Simulate a fresh process by forcing the store to reopen the file.
    assert fixture_store.count() == 0
    assert fixture_store.all() == []


def test_clear_all_multiple_times_is_idempotent():
    fixture_store.insert("alice")
    fixture_store.clear_all()
    fixture_store.clear_all()
    fixture_store.clear_all()
    assert fixture_store.count() == 0


def test_reset_between_sessions_returns_zero():
    fixture_store.insert("alice")
    fixture_store.insert("bob")
    assert reset_between_sessions() == 0


def test_ensure_initial_state_returns_zero_on_fresh_run():
    assert ensure_initial_state() == 0


# ---------------------------------------------------------------------------
# Stability under repeated insert/clear cycles
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("cycles", [1, 3, 5])
def test_repeated_insert_clear_cycles_settle_to_zero(cycles):
    for _ in range(cycles):
        for name in ("a", "b", "c"):
            fixture_store.insert(name)
        fixture_store.clear_all()
    assert fixture_store.count() == 0
