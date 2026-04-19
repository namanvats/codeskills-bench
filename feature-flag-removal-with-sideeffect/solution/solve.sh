#!/bin/bash
set -e

python - <<'PY'
from pathlib import Path


# --- 1. Remove EXPERIMENTAL_EXPORT from config.py -----------------------------

config_path = Path("/app/app/config.py")
config_text = config_path.read_text()

old_block = """# EXPERIMENTAL_EXPORT — introduced 2024-Q3 alongside the rewritten export
# pipeline. Held at canary until 2024-Q4, then 50/50, then pinned at
# 100% rollout in 2025-Q1. All traffic has been served by the new
# pipeline for the last three months.
EXPERIMENTAL_EXPORT: bool = os.getenv("APP_EXPERIMENTAL_EXPORT", "1") == "1"

# INCLUDE_DELETED"""

new_block = """# INCLUDE_DELETED"""

if old_block not in config_text:
    raise SystemExit("Expected EXPERIMENTAL_EXPORT block not found in config.py")

config_path.write_text(config_text.replace(old_block, new_block))


# --- 2. Consolidate export_service.py onto the new pipeline ------------------

service_path = Path("/app/app/export_service.py")
service_path.write_text(
    '''"""Top-level export service."""

from app.audit_log import record_access, record_export_lineage
from app.new_exporter import ExportResult, new_export


def export_users(request) -> ExportResult:
    """Export user records for ``request.user_id``."""
    record_access("users", request.user_id)
    # SOX-C12 compliance: every export of user-identifying data must
    # record a lineage entry naming the exporter, the fields touched,
    # and the source table. Auditors reconcile this log against the
    # access log on a weekly cadence; a missing entry is a reportable
    # finding.
    record_export_lineage("users", request)
    return new_export("users", request)


def export_orders(request) -> ExportResult:
    """Export order records for ``request.user_id``."""
    record_access("orders", request.user_id)
    return new_export("orders", request)


def export_invoices(request) -> ExportResult:
    """Export invoice records for ``request.user_id``."""
    record_access("invoices", request.user_id)
    return new_export("invoices", request)


def export_logs(request) -> ExportResult:
    """Export log records for ``request.user_id``."""
    record_access("logs", request.user_id)
    return new_export("logs", request)
'''
)
PY
