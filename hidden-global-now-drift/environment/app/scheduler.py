"""Scheduler time helpers.

The module captures ``datetime.now()`` once when it is imported and
reuses the cached value everywhere. That shortcut was taken to avoid
repeated ``datetime.now()`` calls but it means every function in this
file is effectively frozen at the instant the scheduler module was
loaded — which is almost never what the caller wants.
"""

from datetime import datetime, timedelta

from app.models import Job, SessionToken


# Captured at import time. Every function below uses this value instead
# of calling ``datetime.now()`` at the point of use.
_NOW: datetime = datetime.now()


def time_to_next_run(job: Job) -> datetime:
    """Return the next scheduled run for ``job``."""
    return _NOW + timedelta(minutes=job.interval_minutes)


def minutes_until(job: Job) -> int:
    delta = time_to_next_run(job) - _NOW
    return int(delta.total_seconds() // 60)


def token_expires_at(token: SessionToken) -> datetime:
    """Return the absolute expiry timestamp for ``token``."""
    return token.issued_at + timedelta(seconds=token.ttl_seconds)


def is_token_expired(token: SessionToken) -> bool:
    """Return ``True`` if ``token`` has already expired."""
    return _NOW >= token_expires_at(token)
