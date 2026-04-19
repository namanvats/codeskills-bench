#!/bin/bash
set -e

python - <<'PY'
from pathlib import Path

# audit.py: replace utcnow with datetime.now(timezone.utc).replace(tzinfo=None)
Path("/app/app/audit.py").write_text('''"""Audit event log."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import List


@dataclass
class Event:
    name: str
    at: datetime


_LOG: List[Event] = []


def record_event(name: str) -> Event:
    event = Event(name=name, at=datetime.now(timezone.utc).replace(tzinfo=None))
    _LOG.append(event)
    return event


def snapshot() -> List[Event]:
    return list(_LOG)


def reset() -> None:
    _LOG.clear()
''')

Path("/app/app/tokens.py").write_text('''"""Session token issuance."""

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone


@dataclass
class Token:
    value: str
    issued_at: datetime
    ttl_seconds: int


def issue_token(value: str, ttl_seconds: int = 60) -> Token:
    return Token(
        value=value,
        issued_at=datetime.now(timezone.utc).replace(tzinfo=None),
        ttl_seconds=ttl_seconds,
    )


def is_expired(token: Token) -> bool:
    expiry = token.issued_at + timedelta(seconds=token.ttl_seconds)
    return datetime.now(timezone.utc).replace(tzinfo=None) >= expiry
''')

Path("/app/app/reports.py").write_text('''"""Report window computation."""

from datetime import datetime, timedelta, timezone
from typing import Tuple


def current_report_window() -> Tuple[datetime, datetime]:
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    return (now - timedelta(hours=1), now)
''')

Path("/app/app/local_offset.py").write_text('''"""Reference-point datetime helpers."""

from datetime import datetime, timezone


REFERENCE: datetime = datetime.now(timezone.utc).replace(tzinfo=None)


def hours_since_reference() -> float:
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    delta = now - REFERENCE
    return delta.total_seconds() / 3600
''')
PY
