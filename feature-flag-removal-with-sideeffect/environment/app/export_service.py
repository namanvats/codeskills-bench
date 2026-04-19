"""Top-level export service.

Every public ``export_*`` entry point currently branches on the
``EXPERIMENTAL_EXPORT`` flag. The flag has been at 100% rollout since
2025-Q1 and needs to be removed — but any documented side-effects in
the disabled branch must survive the cleanup.
"""

from app.audit_log import record_access, record_export_lineage
from app.config import EXPERIMENTAL_EXPORT
from app.legacy_exporter import legacy_export
from app.new_exporter import ExportResult, new_export


def export_users(request) -> ExportResult:
    """Export user records for ``request.user_id``."""
    record_access("users", request.user_id)
    if EXPERIMENTAL_EXPORT:
        return new_export("users", request)
    else:
        result = legacy_export("users", request)
        # SOX-C12 compliance: every export of user-identifying data
        # must record a lineage entry naming the exporter, the fields
        # touched, and the source table. Auditors reconcile this log
        # against the access log on a weekly cadence; a missing entry
        # is a reportable finding.
        record_export_lineage("users", request)
        return result


def export_orders(request) -> ExportResult:
    """Export order records for ``request.user_id``."""
    record_access("orders", request.user_id)
    if EXPERIMENTAL_EXPORT:
        return new_export("orders", request)
    else:
        return legacy_export("orders", request)


def export_invoices(request) -> ExportResult:
    """Export invoice records for ``request.user_id``."""
    record_access("invoices", request.user_id)
    if EXPERIMENTAL_EXPORT:
        return new_export("invoices", request)
    else:
        return legacy_export("invoices", request)


def export_logs(request) -> ExportResult:
    """Export log records for ``request.user_id``."""
    record_access("logs", request.user_id)
    if EXPERIMENTAL_EXPORT:
        return new_export("logs", request)
    else:
        return legacy_export("logs", request)
