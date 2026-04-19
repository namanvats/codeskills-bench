"""Helpers unrelated to DST math."""

from datetime import datetime


def iso(utc_dt: datetime) -> str:
    return utc_dt.isoformat()


def ensure_aware(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        raise ValueError("datetime must be timezone-aware")
    return dt
