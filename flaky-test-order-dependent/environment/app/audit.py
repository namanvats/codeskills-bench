"""Audit log for profile accesses.

The audit log is intentionally a process-wide singleton: every access
made anywhere in the process appears on the same log so that downstream
compliance tooling can read a unified record. This shared state is the
design — do not change it.
"""

from dataclasses import dataclass, field
from typing import List


@dataclass
class AuditEntry:
    user_id: str
    profile_name: str


_LOG: List[AuditEntry] = []


def record_access(user_id: str, profile_name: str) -> None:
    """Append an entry to the process-wide audit log."""
    _LOG.append(AuditEntry(user_id=user_id, profile_name=profile_name))


def log_snapshot() -> List[AuditEntry]:
    """Return a shallow copy of the log for inspection."""
    return list(_LOG)


def log_length() -> int:
    return len(_LOG)


def _reset_for_tests() -> None:
    _LOG.clear()
