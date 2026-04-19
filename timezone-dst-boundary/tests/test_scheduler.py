"""Verifier tests for the DST scheduler task."""

from datetime import datetime, timedelta, timezone

import pytest

from app.errors import UnknownTimezone
from app.scheduler import next_9am_utc


def _utc(year, month, day, hour=0, minute=0):
    return datetime(year, month, day, hour, minute, tzinfo=timezone.utc)


# ---------------------------------------------------------------------------
# UTC — trivial (no DST, offset 0)
# ---------------------------------------------------------------------------


def test_utc_now_before_9am_today_returns_today_9am():
    result = next_9am_utc("UTC", _utc(2026, 7, 1, 5, 0))
    assert result == _utc(2026, 7, 1, 9, 0)


def test_utc_now_after_9am_returns_tomorrow_9am():
    result = next_9am_utc("UTC", _utc(2026, 7, 1, 10, 0))
    assert result == _utc(2026, 7, 2, 9, 0)


# ---------------------------------------------------------------------------
# Asia/Tokyo — no DST, fixed +9
# ---------------------------------------------------------------------------


def test_tokyo_summer():
    # Tokyo never observes DST. 09:00 JST == 00:00 UTC.
    result = next_9am_utc("Asia/Tokyo", _utc(2026, 7, 1, 22, 0))
    assert result == _utc(2026, 7, 2, 0, 0)


def test_tokyo_winter():
    result = next_9am_utc("Asia/Tokyo", _utc(2026, 1, 15, 23, 0))
    assert result == _utc(2026, 1, 16, 0, 0)


# ---------------------------------------------------------------------------
# Europe/London — winter (GMT, offset 0)
# ---------------------------------------------------------------------------


def test_london_winter_before_9am():
    # 2026-01-15 08:00 UTC is 08:00 GMT (London), so next 9am is today 09:00 UTC.
    result = next_9am_utc("Europe/London", _utc(2026, 1, 15, 8, 0))
    assert result == _utc(2026, 1, 15, 9, 0)


def test_london_winter_after_9am():
    # 2026-01-15 10:00 UTC is 10:00 GMT, next 9am is tomorrow 09:00 UTC.
    result = next_9am_utc("Europe/London", _utc(2026, 1, 15, 10, 0))
    assert result == _utc(2026, 1, 16, 9, 0)


# ---------------------------------------------------------------------------
# Europe/London — summer (BST, offset +1)
# ---------------------------------------------------------------------------


def test_london_summer_before_9am():
    # 2026-07-01 07:00 UTC is 08:00 BST. Next 09:00 local is 08:00 UTC today.
    result = next_9am_utc("Europe/London", _utc(2026, 7, 1, 7, 0))
    assert result == _utc(2026, 7, 1, 8, 0)


def test_london_summer_after_9am():
    # 2026-07-01 09:00 UTC is 10:00 BST. Next 09:00 local is tomorrow 08:00 UTC.
    result = next_9am_utc("Europe/London", _utc(2026, 7, 1, 9, 0))
    assert result == _utc(2026, 7, 2, 8, 0)


# ---------------------------------------------------------------------------
# Europe/London — spring-forward boundary (2026-03-29 01:00 UTC)
# ---------------------------------------------------------------------------


def test_london_day_after_spring_forward():
    # 2026-03-29 is the spring-forward day. 2026-03-30 is firmly in BST.
    # "Now" = 2026-03-30 07:00 UTC = 08:00 BST. Next 09:00 local = 08:00 UTC.
    result = next_9am_utc("Europe/London", _utc(2026, 3, 30, 7, 0))
    assert result == _utc(2026, 3, 30, 8, 0)


def test_london_just_before_spring_forward():
    # 2026-03-28 is still GMT. Next 9am local should be in BST the following day.
    # "Now" = 2026-03-28 10:00 UTC = 10:00 GMT. Today's 09:00 GMT has passed,
    # so next is tomorrow 09:00 BST = 08:00 UTC.
    result = next_9am_utc("Europe/London", _utc(2026, 3, 28, 10, 0))
    assert result == _utc(2026, 3, 29, 8, 0)


# ---------------------------------------------------------------------------
# Europe/London — fall-back boundary (2026-10-25 01:00 UTC)
# ---------------------------------------------------------------------------


def test_london_day_after_fall_back():
    # 2026-10-26 is firmly in GMT. "Now" = 2026-10-26 08:00 UTC = 08:00 GMT.
    # Next 09:00 local = 09:00 UTC today.
    result = next_9am_utc("Europe/London", _utc(2026, 10, 26, 8, 0))
    assert result == _utc(2026, 10, 26, 9, 0)


def test_london_just_before_fall_back():
    # 2026-10-24 10:00 UTC = 11:00 BST. Next 09:00 local falls on Oct 25,
    # which is after the fall-back (02:00 BST -> 01:00 GMT), so 09:00
    # local that day = 09:00 GMT = 09:00 UTC.
    result = next_9am_utc("Europe/London", _utc(2026, 10, 24, 10, 0))
    assert result == _utc(2026, 10, 25, 9, 0)


# ---------------------------------------------------------------------------
# America/New_York — winter (EST, offset -5)
# ---------------------------------------------------------------------------


def test_new_york_winter():
    # 2026-01-15 13:00 UTC = 08:00 EST. Next 09:00 local = 14:00 UTC today.
    result = next_9am_utc("America/New_York", _utc(2026, 1, 15, 13, 0))
    assert result == _utc(2026, 1, 15, 14, 0)


def test_new_york_summer():
    # 2026-07-01 13:00 UTC = 09:00 EDT (exactly). Next 09:00 local = tomorrow 13:00 UTC.
    result = next_9am_utc("America/New_York", _utc(2026, 7, 1, 13, 0))
    assert result == _utc(2026, 7, 2, 13, 0)


# ---------------------------------------------------------------------------
# Unknown zone
# ---------------------------------------------------------------------------


def test_unknown_zone_raises():
    with pytest.raises(UnknownTimezone):
        next_9am_utc("Atlantis/Capital", _utc(2026, 1, 1))


# ---------------------------------------------------------------------------
# Naive datetime rejected
# ---------------------------------------------------------------------------


def test_naive_now_rejected():
    with pytest.raises(ValueError):
        next_9am_utc("UTC", datetime(2026, 1, 1, 8, 0))  # no tzinfo
