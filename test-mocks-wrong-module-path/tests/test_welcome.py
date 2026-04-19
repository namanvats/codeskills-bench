"""Verifier tests for the welcome-email task."""

import pytest

from app.audit import reset, snapshot
from app.errors import InvalidAddress
from app.normalizer import normalize_email
from app.service import send_reset, send_welcome


@pytest.fixture(autouse=True)
def _reset_audit():
    reset()
    yield
    reset()


# ---------------------------------------------------------------------------
# The real bug — welcome delivery must use the normalised address
# ---------------------------------------------------------------------------


def test_welcome_delivers_to_lowercase_address():
    result = send_welcome("Alice@Example.COM")
    assert result == "alice@example.com"


def test_welcome_delivers_to_trimmed_address():
    result = send_welcome(" bob@example.com ")
    assert result == "bob@example.com"


def test_welcome_delivers_to_fully_normalised_address():
    result = send_welcome("  CAROL@Example.COM ")
    assert result == "carol@example.com"


# ---------------------------------------------------------------------------
# Audit log observes the normalised address
# ---------------------------------------------------------------------------


def test_audit_log_records_normalised_recipient():
    send_welcome("DAVE@Example.COM")
    entries = snapshot()
    assert len(entries) == 1
    assert entries[0]["to"] == "dave@example.com"


def test_multiple_welcome_calls_all_normalise():
    send_welcome("Eve@Example.com")
    send_welcome(" FRANK@example.com")
    addresses = [entry["to"] for entry in snapshot()]
    assert addresses == ["eve@example.com", "frank@example.com"]


# ---------------------------------------------------------------------------
# Reset helper shares the same bug — fix must apply to both
# ---------------------------------------------------------------------------


def test_reset_also_delivers_to_normalised_address():
    result = send_reset(" Gwen@Example.COM ")
    assert result == "gwen@example.com"


def test_reset_audit_entry_is_normalised():
    send_reset("HANK@Example.COM")
    entries = snapshot()
    assert entries[0]["to"] == "hank@example.com"


# ---------------------------------------------------------------------------
# Invalid addresses still rejected
# ---------------------------------------------------------------------------


def test_missing_at_symbol_raises():
    with pytest.raises(InvalidAddress):
        send_welcome("not-an-email")


def test_empty_string_raises():
    with pytest.raises(InvalidAddress):
        send_welcome("   ")


# ---------------------------------------------------------------------------
# normalize_email itself — sanity
# ---------------------------------------------------------------------------


def test_normalizer_lowercases_and_trims():
    assert normalize_email(" ALICE@example.COM ") == "alice@example.com"


def test_normalizer_rejects_non_string():
    with pytest.raises(InvalidAddress):
        normalize_email(123)


# ---------------------------------------------------------------------------
# Regression — no double-normalisation (idempotent)
# ---------------------------------------------------------------------------


def test_already_normalised_address_unchanged():
    result = send_welcome("ivy@example.com")
    assert result == "ivy@example.com"


def test_delivery_is_exactly_one_audit_entry_per_call():
    send_welcome("jim@example.com")
    assert len(snapshot()) == 1
    send_welcome("kate@example.com")
    assert len(snapshot()) == 2
