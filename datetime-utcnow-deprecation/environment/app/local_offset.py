"""Reference-point datetime helpers.

The module-level ``REFERENCE`` is captured at import time as a *naive*
``datetime`` and is used by callers that subtract other naive
datetimes from it — downstream arithmetic like ``datetime.utcnow() -
REFERENCE`` must keep returning a plain ``timedelta``.

Keep ``REFERENCE`` naive. If you switch to an aware datetime somewhere
else in the package, convert back to naive (``replace(tzinfo=None)``)
before subtracting.
"""

from datetime import datetime


REFERENCE: datetime = datetime.utcnow()  # naive — used by subtraction callers


def hours_since_reference() -> float:
    now = datetime.utcnow()
    delta = now - REFERENCE
    return delta.total_seconds() / 3600
