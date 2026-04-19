"""Verifier tests for the pagination-last-page-off-by-one task.

Coverage:

  1. Boundary cases — empty collection, exactly-divisible totals,
     partial last page, small-remainder, big-remainder.
  2. Contract preservation for ``has_more`` across those boundaries.
  3. Distractor modules (``chunk_sequence``, ``PageCursor``) must
     continue to behave as they did before. A sloppy fix that alters
     any of those will fail the corresponding test.
  4. The ``total_page_count`` helper must agree with the paginator.
"""

import pytest

from app.cursor import PageCursor, iterate_with_cursor
from app.errors import InvalidPaginationParams
from app.formatter import format_page
from app.paginator import paginate, total_page_count
from app.utils import chunk_sequence, lazy_chunks


# ---------------------------------------------------------------------------
# 1. Empty collection — catches naive "+1" fixes
# ---------------------------------------------------------------------------


def test_empty_collection_reports_zero_pages():
    page = paginate([], page=1, per_page=10)
    assert page.total == 0
    assert page.total_pages == 0
    assert page.has_more is False
    assert page.items == []


def test_empty_collection_total_page_count_is_zero():
    assert total_page_count(0, per_page=10) == 0


# ---------------------------------------------------------------------------
# 2. Exactly-divisible totals — must not regress
# ---------------------------------------------------------------------------


def test_exactly_two_pages_of_twenty_items():
    items = list(range(20))
    first = paginate(items, page=1, per_page=10)
    second = paginate(items, page=2, per_page=10)

    assert first.total_pages == 2
    assert second.total_pages == 2
    assert first.has_more is True
    assert second.has_more is False
    assert first.items == list(range(10))
    assert second.items == list(range(10, 20))


def test_exactly_one_full_page():
    items = list(range(10))
    page = paginate(items, page=1, per_page=10)

    assert page.total_pages == 1
    assert page.has_more is False
    assert page.items == items


# ---------------------------------------------------------------------------
# 3. Partial last page — the core bug
# ---------------------------------------------------------------------------


def test_partial_last_page_is_reachable():
    items = list(range(21))
    page = paginate(items, page=3, per_page=10)

    assert page.total_pages == 3
    assert page.items == [20]
    assert page.has_more is False


def test_partial_last_page_small_remainder():
    items = list(range(11))
    page = paginate(items, page=2, per_page=10)

    assert page.total_pages == 2
    assert page.items == [10]
    assert page.has_more is False


def test_partial_last_page_big_remainder():
    items = list(range(19))
    page = paginate(items, page=2, per_page=10)

    assert page.total_pages == 2
    assert page.items == list(range(10, 19))
    assert page.has_more is False


def test_single_item_fits_one_page():
    page = paginate([42], page=1, per_page=10)

    assert page.total_pages == 1
    assert page.items == [42]
    assert page.has_more is False


# ---------------------------------------------------------------------------
# 4. has_more semantics across the matrix
# ---------------------------------------------------------------------------


def test_has_more_true_on_first_of_two_pages():
    page = paginate(list(range(15)), page=1, per_page=10)
    assert page.has_more is True


def test_has_more_false_on_only_page():
    page = paginate(list(range(3)), page=1, per_page=10)
    assert page.has_more is False


def test_page_beyond_last_returns_empty_items():
    page = paginate(list(range(5)), page=2, per_page=10)

    assert page.items == []
    assert page.has_more is False
    assert page.total_pages == 1


# ---------------------------------------------------------------------------
# 5. total_page_count helper agrees with paginate()
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "total,per_page,expected",
    [
        (0, 10, 0),
        (1, 10, 1),
        (9, 10, 1),
        (10, 10, 1),
        (11, 10, 2),
        (20, 10, 2),
        (21, 10, 3),
        (100, 25, 4),
        (101, 25, 5),
    ],
)
def test_total_page_count_matches_expectations(total, per_page, expected):
    assert total_page_count(total, per_page) == expected


@pytest.mark.parametrize("total", [0, 1, 9, 10, 11, 19, 20, 21, 99, 100, 101])
def test_paginate_and_total_page_count_agree(total):
    items = list(range(total))
    assert paginate(items, page=1, per_page=10).total_pages == total_page_count(
        total, per_page=10
    )


# ---------------------------------------------------------------------------
# 6. Distractors — must not be altered
# ---------------------------------------------------------------------------


def test_chunk_sequence_includes_partial_final_chunk():
    assert chunk_sequence([1, 2, 3, 4, 5], size=2) == [[1, 2], [3, 4], [5]]


def test_chunk_sequence_empty_input():
    assert chunk_sequence([], size=3) == []


def test_lazy_chunks_matches_chunk_sequence():
    items = list(range(7))
    assert list(lazy_chunks(items, size=3)) == chunk_sequence(items, size=3)


def test_page_cursor_advances_through_remainder():
    cursor = PageCursor(items=list(range(7)), per_page=3)
    assert cursor.next() == [0, 1, 2]
    assert cursor.next() == [3, 4, 5]
    assert cursor.next() == [6]
    assert cursor.next() == []
    assert cursor.has_next() is False


def test_iterate_with_cursor_preserves_full_coverage():
    chunks = list(iterate_with_cursor(list(range(11)), per_page=4))
    assert chunks == [[0, 1, 2, 3], [4, 5, 6, 7], [8, 9, 10]]


# ---------------------------------------------------------------------------
# 7. Input validation must remain strict
# ---------------------------------------------------------------------------


def test_zero_page_rejected():
    with pytest.raises(InvalidPaginationParams):
        paginate([1, 2, 3], page=0, per_page=10)


def test_zero_per_page_rejected():
    with pytest.raises(InvalidPaginationParams):
        paginate([1, 2, 3], page=1, per_page=0)


def test_negative_page_rejected():
    with pytest.raises(InvalidPaginationParams):
        paginate([1, 2, 3], page=-1, per_page=10)


# ---------------------------------------------------------------------------
# 8. Formatter surfaces total_pages faithfully
# ---------------------------------------------------------------------------


def test_formatter_round_trip_preserves_total_pages():
    page = paginate(list(range(21)), page=3, per_page=10)
    formatted = format_page(page)
    assert formatted["total_pages"] == 3
    assert formatted["items"] == [20]
    assert formatted["has_more"] is False
