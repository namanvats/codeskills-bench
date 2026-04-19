"""Main parser entry points.

NOTE: this file is in the middle of an unfinished merge between
``feature/streaming-parser`` and ``refactor/unified-buffer``. The
batch ``parse`` function below references the old ``Buffer.fill``
method that no longer exists on one side of the merge. Conflict
markers must be resolved so the remaining call site uses whichever
Buffer API survives the merge.
"""

import io
from typing import List, Optional, Union

from app.buffer import Buffer, DEFAULT_CHUNK_SIZE
from app.formats import decode, detect_format
from app.models import ParseResult, Record
from app.validators import ensure_bytes, ensure_positive


def parse(data: Union[bytes, str], fmt: Optional[str] = None) -> ParseResult:
    """Parse ``data`` in one shot and return a :class:`ParseResult`."""
    payload = ensure_bytes(data)
    buffer = Buffer()

<<<<<<< HEAD
    buffer.fill(io.BytesIO(payload))
    raw = buffer.bytes()
=======
    buffer.fill_from_source(io.BytesIO(payload))
    # Drain the buffer one chunk at a time; the chunked reader is
    # indistinguishable from the old one-shot read for a bytes-backed
    # source but keeps the API consistent with the streaming path.
    while True:
        chunk = buffer.fill_chunk(DEFAULT_CHUNK_SIZE)
        if not chunk:
            break
    raw = buffer.bytes()
>>>>>>> refactor/unified-buffer

    resolved_format = fmt or detect_format(raw)
    records: List[Record] = decode(raw, resolved_format)
    return ParseResult(records=records, format=resolved_format)


def parse_batch_from_path(path: str, fmt: Optional[str] = None) -> ParseResult:
    """Convenience wrapper that reads ``path`` from disk and parses it."""
    with open(path, "rb") as fh:
        return parse(fh.read(), fmt=fmt)
