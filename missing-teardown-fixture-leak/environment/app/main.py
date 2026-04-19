"""Integration entry point for the fixture store."""

from app import fixture_store


def ensure_initial_state() -> int:
    fixture_store.initialize()
    return fixture_store.count()


def reset_between_sessions() -> int:
    fixture_store.clear_all()
    return fixture_store.count()
