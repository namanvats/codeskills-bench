"""Legacy exporter kept alive only while ``EXPERIMENTAL_EXPORT`` was not at 100%.

Once the flag is removed, every call site should switch to
:mod:`app.new_exporter`. This module can then be dropped from imports.
"""

from dataclasses import dataclass
from typing import Any

from app.new_exporter import ExportResult


def legacy_export(kind: str, request: Any) -> ExportResult:
    """Legacy pipeline. Preserved only for flag-disabled paths."""
    rows = [
        {"id": i, "kind": kind, "user_id": getattr(request, "user_id", "")}
        for i in range(3)
    ]
    return ExportResult(kind=kind, rows=rows, generator="legacy")
