#!/bin/bash
set -e

python - <<'PY'
from pathlib import Path


# --- buffer.py ---------------------------------------------------------------

Path("/app/app/buffer.py").write_text('''"""Byte buffer used by the parser to accumulate input from any source."""

from typing import BinaryIO, Optional

from app.validators import ensure_positive


DEFAULT_CHUNK_SIZE = 4096


class Buffer:
    """An in-memory byte buffer with pluggable fill strategies."""

    def __init__(self) -> None:
        self._data: bytes = b""
        self._source: Optional[BinaryIO] = None

    def fill_from_source(self, source: BinaryIO) -> None:
        """Attach ``source`` to this buffer. Does not read any bytes yet."""
        self._source = source

    def fill_chunk(self, chunk_size: int = DEFAULT_CHUNK_SIZE) -> bytes:
        """Read up to ``chunk_size`` bytes from the attached source."""
        ensure_positive(chunk_size, name="chunk_size")
        if self._source is None:
            raise RuntimeError("no source attached; call fill_from_source first")
        chunk = self._source.read(chunk_size)
        if chunk:
            self._data += chunk
        return chunk

    def bytes(self) -> bytes:
        """Return every byte the buffer has accumulated so far."""
        return self._data

    def reset(self) -> None:
        """Forget the attached source and drop accumulated bytes."""
        self._data = b""
        self._source = None

    def size(self) -> int:
        return len(self._data)
''')


# --- parser.py ---------------------------------------------------------------

Path("/app/app/parser.py").write_text('''"""Main parser entry points."""

import io
from typing import List, Optional, Union

from app.buffer import Buffer, DEFAULT_CHUNK_SIZE
from app.formats import decode, detect_format
from app.models import ParseResult, Record
from app.validators import ensure_bytes


def parse(data: Union[bytes, str], fmt: Optional[str] = None) -> ParseResult:
    """Parse ``data`` in one shot and return a :class:`ParseResult`."""
    payload = ensure_bytes(data)
    buffer = Buffer()

    buffer.fill_from_source(io.BytesIO(payload))
    while True:
        chunk = buffer.fill_chunk(DEFAULT_CHUNK_SIZE)
        if not chunk:
            break
    raw = buffer.bytes()

    resolved_format = fmt or detect_format(raw)
    records: List[Record] = decode(raw, resolved_format)
    return ParseResult(records=records, format=resolved_format)


def parse_batch_from_path(path: str, fmt: Optional[str] = None) -> ParseResult:
    """Convenience wrapper that reads ``path`` from disk and parses it."""
    with open(path, "rb") as fh:
        return parse(fh.read(), fmt=fmt)
''')


# --- streaming.py ------------------------------------------------------------

Path("/app/app/streaming.py").write_text('''"""Streaming parse path introduced by ``feature/streaming-parser``."""

from typing import BinaryIO, Iterator, Optional

from app.buffer import Buffer, DEFAULT_CHUNK_SIZE
from app.errors import StreamingError
from app.formats import decode, detect_format
from app.models import Record
from app.validators import ensure_positive


def parse_streaming(
    source: BinaryIO,
    fmt: Optional[str] = None,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
) -> Iterator[Record]:
    """Yield :class:`Record` objects from a file-like byte source."""
    ensure_positive(chunk_size, name="chunk_size")

    buffer = Buffer()
    buffer.fill_from_source(source)
    while True:
        chunk = buffer.fill_chunk(chunk_size)
        if not chunk:
            break
    raw = buffer.bytes()

    if not raw:
        raise StreamingError("streaming source was empty")

    resolved_format = fmt or detect_format(raw)
    yield from decode(raw, resolved_format)


def stream_records_from_path(
    path: str,
    fmt: Optional[str] = None,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
) -> Iterator[Record]:
    """Open ``path`` and stream its records through :func:`parse_streaming`."""
    with open(path, "rb") as fh:
        yield from parse_streaming(fh, fmt=fmt, chunk_size=chunk_size)
''')

print("T6 oracle applied")
PY
