"""Verifier tests for the greedy-regex task."""

import pytest

from app.main import count_messages
from app.parser import (
    extract_messages,
    extract_request_ids,
    extract_timestamps,
)


# ---------------------------------------------------------------------------
# Single-message parsing — must not regress
# ---------------------------------------------------------------------------


def test_single_inline_message():
    assert extract_messages("<msg>hello</msg>") == ["hello"]


def test_single_multiline_message_preserves_newlines():
    text = "<msg>line one\nline two\nline three</msg>"
    assert extract_messages(text) == ["line one\nline two\nline three"]


def test_single_message_with_surrounding_noise():
    text = "[info] <msg>payload</msg> tail"
    assert extract_messages(text) == ["payload"]


# ---------------------------------------------------------------------------
# The core bug — multiple messages must be independent
# ---------------------------------------------------------------------------


def test_two_messages_on_separate_lines():
    text = "<msg>alpha</msg>\n<msg>beta</msg>"
    assert extract_messages(text) == ["alpha", "beta"]


def test_two_multiline_messages():
    text = "<msg>alpha\nbody</msg>\n<msg>beta\nbody</msg>"
    assert extract_messages(text) == ["alpha\nbody", "beta\nbody"]


def test_three_messages_do_not_concatenate():
    text = "<msg>a</msg>\n<msg>b</msg>\n<msg>c</msg>"
    assert extract_messages(text) == ["a", "b", "c"]


def test_messages_with_noise_in_between():
    text = "prefix <msg>first</msg> junk <msg>second</msg> tail"
    assert extract_messages(text) == ["first", "second"]


def test_many_messages_in_sequence():
    text = "\n".join(f"<msg>n={i}</msg>" for i in range(10))
    assert extract_messages(text) == [f"n={i}" for i in range(10)]


# ---------------------------------------------------------------------------
# Multi-line content preservation — the trap against "just remove DOTALL"
# ---------------------------------------------------------------------------


def test_multiline_body_preserved_across_many_messages():
    text = "<msg>a\nb\nc</msg>\n<msg>d\ne</msg>"
    result = extract_messages(text)
    assert result[0].split("\n") == ["a", "b", "c"]
    assert result[1].split("\n") == ["d", "e"]


def test_multiline_body_with_blank_line():
    text = "<msg>line1\n\nline3</msg>"
    assert extract_messages(text) == ["line1\n\nline3"]


# ---------------------------------------------------------------------------
# Edge cases
# ---------------------------------------------------------------------------


def test_no_messages_returns_empty():
    assert extract_messages("nothing to see") == []


def test_empty_input_returns_empty():
    assert extract_messages("") == []


def test_unclosed_tag_is_not_matched():
    assert extract_messages("<msg>never closed") == []


def test_only_closing_tag_is_not_matched():
    assert extract_messages("payload</msg>") == []


# ---------------------------------------------------------------------------
# Unrelated patterns — must not be touched
# ---------------------------------------------------------------------------


def test_request_id_extraction_still_works():
    text = "request_id=abc-1 request_id=xyz-2"
    assert extract_request_ids(text) == ["abc-1", "xyz-2"]


def test_timestamp_extraction_still_works():
    text = "[2026-01-01] hello [2026-02-03] world"
    assert extract_timestamps(text) == ["[2026-01-01]", "[2026-02-03]"]


# ---------------------------------------------------------------------------
# Integration helper
# ---------------------------------------------------------------------------


def test_count_messages_matches_extraction_length():
    text = "<msg>a</msg>\n<msg>b</msg>\n<msg>c</msg>"
    assert count_messages(text) == 3
