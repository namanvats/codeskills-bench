"""Audit event log."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List


@dataclass
class Event:
    name: str
    at: datetime


_LOG: List[Event] = []


def record_event(name: str) -> Event:
    event = Event(name=name, at=datetime.utcnow())
    _LOG.append(event)
    return event


def snapshot() -> List[Event]:
    return list(_LOG)


def reset() -> None:
    _LOG.clear()
