"""Current-generation exporter used once ``EXPERIMENTAL_EXPORT`` went to 100%."""

from dataclasses import dataclass
from typing import Any


@dataclass
class ExportResult:
    kind: str
    rows: list
    generator: str = "new"


def new_export(kind: str, request: Any) -> ExportResult:
    """Return an :class:`ExportResult` produced by the new pipeline."""
    # The real implementation would stream from a data warehouse; here
    # we return a deterministic shape so that tests can assert on it.
    rows = [
        {"id": i, "kind": kind, "user_id": getattr(request, "user_id", "")}
        for i in range(3)
    ]
    return ExportResult(kind=kind, rows=rows, generator="new")
