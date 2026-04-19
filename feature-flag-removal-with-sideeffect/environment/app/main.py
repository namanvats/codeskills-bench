"""Integration entry point for downstream callers."""

from dataclasses import dataclass, field
from typing import Tuple

from app.export_service import (
    export_invoices,
    export_logs,
    export_orders,
    export_users,
)
from app.validators import ensure_request_is_valid


@dataclass
class ExportRequest:
    """Request parameters passed through the export pipeline."""

    user_id: str
    kind: str
    fields: Tuple[str, ...] = field(default_factory=tuple)


_ROUTES = {
    "users": export_users,
    "orders": export_orders,
    "invoices": export_invoices,
    "logs": export_logs,
}


def run_export(request: ExportRequest):
    """Dispatch ``request.kind`` to the appropriate ``export_*`` function."""
    ensure_request_is_valid(request)
    handler = _ROUTES.get(request.kind)
    if handler is None:
        raise ValueError(f"unknown export kind: {request.kind!r}")
    return handler(request)
