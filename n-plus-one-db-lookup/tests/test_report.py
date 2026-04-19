"""Verifier tests for the N+1 report task.

Covers four axes:

  1. Lookup-count — the report must issue at most a small fixed number
     of lookups regardless of input size.
  2. Correctness — row contents match the single-lookup reference.
  3. Ordering — rows appear in the same order as the input ids.
  4. Error propagation — missing ids still raise the same exceptions.
"""

import pytest

from app.errors import AddressNotFound, OrderNotFound, UserNotFound
from app.fixtures import build_repository
from app.main import run_report
from app.models import Address, Order, ReportRow, User
from app.report import OrderReport
from app.repository import OrderRepository


# ---------------------------------------------------------------------------
# 1. Lookup count — the core performance contract
# ---------------------------------------------------------------------------


MAX_LOOKUPS = 3


def test_single_order_uses_bounded_lookups():
    repo = build_repository(10)
    rows = run_report(repo, [1])
    assert len(rows) == 1
    assert repo.lookup_count() <= MAX_LOOKUPS


def test_fifty_orders_use_bounded_lookups():
    repo = build_repository(50)
    rows = run_report(repo, list(range(1, 51)))
    assert len(rows) == 50
    assert repo.lookup_count() <= MAX_LOOKUPS, (
        f"expected at most {MAX_LOOKUPS} lookups, got {repo.lookup_count()}"
    )


def test_one_hundred_orders_use_bounded_lookups():
    repo = build_repository(100)
    rows = run_report(repo, list(range(1, 101)))
    assert len(rows) == 100
    assert repo.lookup_count() <= MAX_LOOKUPS


def test_repeated_ids_do_not_inflate_lookup_count():
    repo = build_repository(5)
    repeated = [1, 2, 1, 3, 2, 1]
    rows = run_report(repo, repeated)
    assert len(rows) == len(repeated)
    assert repo.lookup_count() <= MAX_LOOKUPS


# ---------------------------------------------------------------------------
# 2. Correctness — rows match the reference
# ---------------------------------------------------------------------------


def _reference_row(repo: OrderRepository, oid: int) -> ReportRow:
    """Recompute a row through direct single-row access for comparison."""
    order = repo.get_order(oid)
    user = repo.get_user(order.user_id)
    address = repo.get_address(user.address_id)
    return ReportRow(
        order_id=order.id,
        user_name=user.name,
        city=address.city,
        total_cents=order.total_cents,
    )


def test_report_rows_match_single_lookup_reference():
    # Build two repositories with identical fixtures so the reference
    # call does not inflate the counter on the repo under test.
    repo_subject = build_repository(10)
    repo_reference = build_repository(10)

    rows = run_report(repo_subject, [3, 5, 7])
    expected = [_reference_row(repo_reference, oid) for oid in (3, 5, 7)]
    assert rows == expected


# ---------------------------------------------------------------------------
# 3. Ordering — rows must match input order
# ---------------------------------------------------------------------------


def test_rows_preserve_input_order():
    repo = build_repository(20)
    order_ids = [7, 2, 18, 1, 10]
    rows = run_report(repo, order_ids)
    assert [row.order_id for row in rows] == order_ids


def test_rows_preserve_order_with_duplicates():
    repo = build_repository(5)
    order_ids = [3, 1, 3, 2, 1]
    rows = run_report(repo, order_ids)
    assert [row.order_id for row in rows] == order_ids


# ---------------------------------------------------------------------------
# 4. Empty input
# ---------------------------------------------------------------------------


def test_empty_input_returns_empty_rows():
    repo = build_repository(10)
    rows = run_report(repo, [])
    assert rows == []


def test_empty_input_does_not_hit_repository_more_than_once():
    repo = build_repository(10)
    run_report(repo, [])
    assert repo.lookup_count() <= 1


# ---------------------------------------------------------------------------
# 5. Error propagation — missing rows still raise
# ---------------------------------------------------------------------------


def test_missing_order_id_raises_order_not_found():
    repo = build_repository(5)
    with pytest.raises(OrderNotFound):
        run_report(repo, [1, 2, 999])


def test_missing_user_raises_user_not_found():
    # Construct a repo where order 1 references a user that was never loaded.
    orphan_order = Order(id=1, user_id=999, total_cents=42)
    repo = OrderRepository(
        orders={1: orphan_order},
        users={},
        addresses={},
    )
    repo.reset_counter()
    with pytest.raises(UserNotFound):
        run_report(repo, [1])


def test_missing_address_raises_address_not_found():
    orphan_user = User(id=1, name="u", address_id=999)
    orphan_order = Order(id=1, user_id=1, total_cents=42)
    repo = OrderRepository(
        orders={1: orphan_order},
        users={1: orphan_user},
        addresses={},
    )
    repo.reset_counter()
    with pytest.raises(AddressNotFound):
        run_report(repo, [1])


# ---------------------------------------------------------------------------
# 6. Traps — ensure the fix does not route through all_orders() shortcut
# ---------------------------------------------------------------------------


def test_report_does_not_route_through_full_table_scan():
    """all_orders() inflates the counter by N; a fix that uses it fails here."""
    repo = build_repository(100)
    run_report(repo, [1, 2, 3])
    # Even three orders through all_orders would add 100 to the counter.
    assert repo.lookup_count() <= MAX_LOOKUPS
