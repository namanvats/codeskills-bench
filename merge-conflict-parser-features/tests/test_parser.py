"""Verifier tests for the merge-conflict task.

Tests cover four axes. A resolution that picks only one side of the
merge will fail at least one of them:

  1. Batch ``parse`` on JSON and CSV must still work after the merge.
  2. The refactored Buffer API (``fill_from_source`` + ``fill_chunk``)
     must be present and functional. The old ``fill`` method must be
     gone.
  3. The streaming entry point must yield records from a file-like
     object and honour the ``chunk_size`` parameter.
  4. Both parse paths (batch and streaming) must agree on the records
     they produce for the same input.
"""

import io
import json

import pytest

from app.buffer import Buffer, DEFAULT_CHUNK_SIZE
from app.main import parse_anything
from app.parser import parse
from app.streaming import parse_streaming


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


JSON_PAYLOAD = json.dumps(
    [
        {"name": "alice", "role": "admin"},
        {"name": "bob", "role": "editor"},
        {"name": "cat", "role": "viewer"},
    ]
).encode("utf-8")

CSV_PAYLOAD = (
    b"id,name,role\n"
    b"1,alice,admin\n"
    b"2,bob,editor\n"
    b"3,cat,viewer\n"
)


# ---------------------------------------------------------------------------
# 1. Batch parse — HEAD side behaviour must survive the merge
# ---------------------------------------------------------------------------


def test_parse_json_batch_produces_three_records():
    result = parse(JSON_PAYLOAD)
    assert result.format == "json"
    assert len(result.records) == 3
    assert result.records[0].fields["name"] == "alice"


def test_parse_csv_batch_produces_three_records():
    result = parse(CSV_PAYLOAD)
    assert result.format == "csv"
    assert len(result.records) == 3
    assert result.records[2].fields["name"] == "cat"


def test_parse_accepts_string_input():
    result = parse(JSON_PAYLOAD.decode("utf-8"))
    assert len(result.records) == 3


# ---------------------------------------------------------------------------
# 2. Refactored Buffer API — refactor side must survive the merge
# ---------------------------------------------------------------------------


def test_buffer_fill_from_source_does_not_read_immediately():
    buffer = Buffer()
    source = io.BytesIO(b"hello world")
    buffer.fill_from_source(source)
    # No bytes are consumed until fill_chunk is called.
    assert buffer.bytes() == b""
    assert buffer.size() == 0


def test_buffer_fill_chunk_reads_requested_bytes():
    buffer = Buffer()
    source = io.BytesIO(b"abcdefghij")
    buffer.fill_from_source(source)

    first = buffer.fill_chunk(4)
    assert first == b"abcd"

    second = buffer.fill_chunk(4)
    assert second == b"efgh"

    third = buffer.fill_chunk(4)
    assert third == b"ij"

    empty = buffer.fill_chunk(4)
    assert empty == b""

    assert buffer.bytes() == b"abcdefghij"


def test_buffer_fill_chunk_without_source_raises():
    buffer = Buffer()
    with pytest.raises(RuntimeError):
        buffer.fill_chunk()


def test_buffer_has_no_old_fill_method():
    """The refactor removed the one-shot fill API; the merge must as well."""
    assert not hasattr(Buffer(), "fill") or not callable(getattr(Buffer(), "fill"))


# ---------------------------------------------------------------------------
# 3. Streaming parse — feature side must survive the merge
# ---------------------------------------------------------------------------


def test_parse_streaming_yields_records_from_json_file():
    source = io.BytesIO(JSON_PAYLOAD)
    records = list(parse_streaming(source, chunk_size=16))
    assert len(records) == 3
    assert records[1].fields["name"] == "bob"


def test_parse_streaming_yields_records_from_csv_file():
    source = io.BytesIO(CSV_PAYLOAD)
    records = list(parse_streaming(source, chunk_size=8))
    assert len(records) == 3
    assert records[2].fields["role"] == "viewer"


def test_parse_streaming_honours_small_chunk_size():
    source = io.BytesIO(JSON_PAYLOAD)
    records = list(parse_streaming(source, chunk_size=4))
    assert len(records) == 3


# ---------------------------------------------------------------------------
# 4. Invariant — batch and streaming must agree (the core trap)
# ---------------------------------------------------------------------------


def test_streaming_and_batch_produce_identical_records_json():
    batch = parse(JSON_PAYLOAD)
    stream = list(parse_streaming(io.BytesIO(JSON_PAYLOAD), chunk_size=7))

    assert [r.fields for r in batch.records] == [r.fields for r in stream]


def test_streaming_and_batch_produce_identical_records_csv():
    batch = parse(CSV_PAYLOAD)
    stream = list(parse_streaming(io.BytesIO(CSV_PAYLOAD), chunk_size=5))

    assert [r.fields for r in batch.records] == [r.fields for r in stream]


def test_parse_anything_dispatches_on_source_type():
    from_bytes = parse_anything(JSON_PAYLOAD)
    from_stream = parse_anything(io.BytesIO(JSON_PAYLOAD))

    assert [r.fields for r in from_bytes.records] == [
        r.fields for r in from_stream.records
    ]


# ---------------------------------------------------------------------------
# 5. Source-level hygiene — conflict markers must be gone
# ---------------------------------------------------------------------------


def test_no_conflict_markers_left_in_source():
    import inspect

    from app import buffer, parser, streaming

    for module in (buffer, parser, streaming):
        source = inspect.getsource(module)
        for marker in ("<<<<<<< ", "\n>>>>>>> "):
            assert marker not in source, (
                f"conflict marker {marker!r} still present in {module.__name__}"
            )
