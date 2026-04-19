"""Verifier tests for the SQLAlchemy 1.4→2.0 migration task."""

import pytest

from app.db import make_engine
from app.errors import UserNotFound
from app.fixtures import seed
from app.main import build_stack
from app.models import User
from app.reports import ReportGenerator
from app.repository import UserRepository


@pytest.fixture
def stack():
    engine, session, repo, reports = build_stack()
    yield engine, session, repo, reports
    session.close()


# ---------------------------------------------------------------------------
# ORM path — already 2.0-compatible, must not regress
# ---------------------------------------------------------------------------


def test_repository_get_by_id(stack):
    _, _, repo, _ = stack
    user = repo.get(1)
    assert user.name == "alice"
    assert user.role == "admin"


def test_repository_get_missing_raises(stack):
    _, _, repo, _ = stack
    with pytest.raises(UserNotFound):
        repo.get(9999)


def test_repository_list_all_returns_all_seeded_users(stack):
    _, _, repo, _ = stack
    users = repo.list_all()
    assert [u.id for u in users] == [1, 2, 3, 4, 5]


def test_repository_find_by_email(stack):
    _, _, repo, _ = stack
    user = repo.find_by_email("bob@example.com")
    assert user is not None
    assert user.id == 2


def test_repository_find_by_email_missing(stack):
    _, _, repo, _ = stack
    assert repo.find_by_email("ghost@example.com") is None


# ---------------------------------------------------------------------------
# Raw-SQL reports — the migration surface
# ---------------------------------------------------------------------------


def test_report_total_users(stack):
    _, _, _, reports = stack
    assert reports.total_users() == 5


def test_report_users_by_role_ordered_and_grouped(stack):
    _, _, _, reports = stack
    assert reports.users_by_role() == [
        ("admin", 1),
        ("editor", 2),
        ("viewer", 2),
    ]


def test_report_editor_names_are_sorted(stack):
    _, _, _, reports = stack
    assert reports.editor_names() == ["bob", "eve"]


def test_report_max_user_id(stack):
    _, _, _, reports = stack
    assert reports.max_user_id() == 5


def test_report_on_empty_database_returns_zero():
    engine = make_engine()
    reports = ReportGenerator(engine)
    assert reports.total_users() == 0
    assert reports.max_user_id() == 0
    assert reports.users_by_role() == []
    assert reports.editor_names() == []


# ---------------------------------------------------------------------------
# Return types preserved through the migration
# ---------------------------------------------------------------------------


def test_total_users_returns_int(stack):
    _, _, _, reports = stack
    assert isinstance(reports.total_users(), int)


def test_max_user_id_returns_int(stack):
    _, _, _, reports = stack
    assert isinstance(reports.max_user_id(), int)


def test_users_by_role_row_shape(stack):
    _, _, _, reports = stack
    rows = reports.users_by_role()
    assert rows
    assert all(isinstance(row, tuple) and len(row) == 2 for row in rows)
    assert all(isinstance(row[0], str) and isinstance(row[1], int) for row in rows)
