"""Verifier tests for the feature-flag-removal task.

The suite exercises three axes:

  1. Every ``export_*`` method still works after the flag is gone, and
     returns data produced by the new pipeline.
  2. The compliance-critical side-effect — the lineage log entry for
     user exports — must continue to fire exactly once per call.
  3. The cleanup is real: the flag constant is gone from the config
     module, and no ``if EXPERIMENTAL_EXPORT`` conditionals remain in
     the export service.
"""

import inspect

import pytest

from app import audit_log, config, export_service
from app.audit_log import get_access_log, get_lineage_log, reset_logs
from app.main import ExportRequest, run_export


# ---------------------------------------------------------------------------
# 1. Behaviour — every export method still works through the new pipeline
# ---------------------------------------------------------------------------


@pytest.fixture(autouse=True)
def _reset_audit_logs():
    reset_logs()
    yield
    reset_logs()


def _user_request(kind: str, user_id: str = "u-1", fields=("a", "b")) -> ExportRequest:
    return ExportRequest(user_id=user_id, kind=kind, fields=fields)


def test_export_users_returns_new_generator_result():
    result = export_service.export_users(_user_request("users"))
    assert result.kind == "users"
    assert result.generator == "new"
    assert len(result.rows) == 3


def test_export_orders_returns_new_generator_result():
    result = export_service.export_orders(_user_request("orders"))
    assert result.kind == "orders"
    assert result.generator == "new"


def test_export_invoices_returns_new_generator_result():
    result = export_service.export_invoices(_user_request("invoices"))
    assert result.kind == "invoices"
    assert result.generator == "new"


def test_export_logs_returns_new_generator_result():
    result = export_service.export_logs(_user_request("logs"))
    assert result.kind == "logs"
    assert result.generator == "new"


def test_main_run_export_dispatches_every_kind():
    for kind in ("users", "orders", "invoices", "logs"):
        result = run_export(_user_request(kind))
        assert result.kind == kind
        assert result.generator == "new"


# ---------------------------------------------------------------------------
# 2. Side-effects — lineage must survive the cleanup; access must still fire
# ---------------------------------------------------------------------------


def test_export_users_records_exactly_one_lineage_entry():
    """The SOX-C12 lineage entry must continue to fire for user exports."""
    export_service.export_users(_user_request("users", user_id="u-99"))

    lineage = get_lineage_log()
    assert len(lineage) == 1
    entry = lineage[0]
    assert entry.kind == "users"
    assert entry.user_id == "u-99"


def test_lineage_not_duplicated_on_repeated_calls():
    for i in range(5):
        export_service.export_users(_user_request("users", user_id=f"u-{i}"))

    assert len(get_lineage_log()) == 5


def test_non_user_exports_do_not_write_lineage():
    """Lineage is user-data-specific; other export kinds must not emit it."""
    export_service.export_orders(_user_request("orders"))
    export_service.export_invoices(_user_request("invoices"))
    export_service.export_logs(_user_request("logs"))

    assert get_lineage_log() == []


def test_access_log_fires_for_every_export():
    for kind in ("users", "orders", "invoices", "logs"):
        export_service.__dict__[f"export_{kind}"](_user_request(kind))

    kinds_seen = [entry.kind for entry in get_access_log()]
    assert kinds_seen == ["users", "orders", "invoices", "logs"]


def test_access_log_not_duplicated_per_call():
    export_service.export_users(_user_request("users"))
    assert len(get_access_log()) == 1


# ---------------------------------------------------------------------------
# 3. Cleanup — the flag and its conditionals must actually be removed
# ---------------------------------------------------------------------------


def test_flag_removed_from_config():
    """``EXPERIMENTAL_EXPORT`` must no longer be a config attribute."""
    assert not hasattr(config, "EXPERIMENTAL_EXPORT")


def test_no_flag_conditionals_in_export_service():
    """The source of export_service must not reference the flag."""
    source = inspect.getsource(export_service)
    assert "EXPERIMENTAL_EXPORT" not in source


def test_export_service_does_not_import_legacy_exporter():
    """Once the flag is gone the legacy pipeline is unused; drop the import."""
    source = inspect.getsource(export_service)
    assert "legacy_export" not in source
    assert "legacy_exporter" not in source


def test_orthogonal_flags_untouched():
    """Flags unrelated to export cleanup must remain defined."""
    assert hasattr(config, "INCLUDE_DELETED")
    assert hasattr(config, "STRICT_VALIDATION")
