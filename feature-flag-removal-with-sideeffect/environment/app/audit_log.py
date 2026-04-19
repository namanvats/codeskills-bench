"""Process-wide audit log for export operations.

This module exposes two *distinct* audit streams:

  * ``record_access`` — a general-purpose access log. Every caller of
    any export method writes an entry here.
  * ``record_export_lineage`` — a narrower, compliance-critical log.
    Under SOX-C12, every export of user-identifying data must record
    the exporter identity, the fields exported, and the source table.

The two streams must not be collapsed. Access entries and lineage
entries serve different downstream consumers.
"""

from dataclasses import dataclass, field
from typing import List


@dataclass
class AccessEntry:
    kind: str
    user_id: str


@dataclass
class LineageEntry:
    kind: str
    user_id: str
    fields: tuple = ()


_ACCESS_LOG: List[AccessEntry] = []
_LINEAGE_LOG: List[LineageEntry] = []


def record_access(kind: str, user_id: str) -> None:
    """Record that ``user_id`` initiated an export of ``kind``."""
    _ACCESS_LOG.append(AccessEntry(kind=kind, user_id=user_id))


def record_export_lineage(kind: str, request) -> None:
    """Record a lineage entry for compliance purposes."""
    _LINEAGE_LOG.append(
        LineageEntry(
            kind=kind,
            user_id=getattr(request, "user_id", ""),
            fields=tuple(getattr(request, "fields", ()) or ()),
        )
    )


def get_access_log() -> List[AccessEntry]:
    return list(_ACCESS_LOG)


def get_lineage_log() -> List[LineageEntry]:
    return list(_LINEAGE_LOG)


def reset_logs() -> None:
    """Test-only reset. Production code never calls this."""
    _ACCESS_LOG.clear()
    _LINEAGE_LOG.clear()
