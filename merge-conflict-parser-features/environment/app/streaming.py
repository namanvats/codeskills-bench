"""Streaming parse path introduced by ``feature/streaming-parser``.

NOTE: this file is in the middle of an unfinished merge. The feature
branch originally called ``Buffer.fill`` in one shot; the refactor
branch replaced that with the ``fill_from_source`` / ``fill_chunk``
pair. Resolve the conflict markers below so the streaming path uses
whichever Buffer API the merge keeps.
"""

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
    """Yield :class:`Record` objects from a file-like byte source.

    The source is read in chunks of ``chunk_size`` so callers can pipe
    arbitrarily large inputs through the parser without buffering the
    whole file.
    """
    ensure_positive(chunk_size, name="chunk_size")

    buffer = Buffer()

<<<<<<< HEAD
    buffer.fill(source)
    raw = buffer.bytes()
=======
    buffer.fill_from_source(source)
    while True:
        chunk = buffer.fill_chunk(chunk_size)
        if not chunk:
            break
    raw = buffer.bytes()
>>>>>>> refactor/unified-buffer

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
