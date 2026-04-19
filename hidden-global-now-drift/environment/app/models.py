"""Value types used by the scheduler."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Job:
    id: int
    name: str
    interval_minutes: int


@dataclass(frozen=True)
class SessionToken:
    token: str
    issued_at: datetime
    ttl_seconds: int
