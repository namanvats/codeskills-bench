"""Byte buffer used by the parser to accumulate input from any source.

NOTE: this file is in the middle of an unfinished merge between
``feature/streaming-parser`` and ``refactor/unified-buffer``. Conflict
markers below must be resolved before anything works.
"""

from typing import BinaryIO, Optional

from app.validators import ensure_positive


DEFAULT_CHUNK_SIZE = 4096


class Buffer:
    """An in-memory byte buffer with pluggable fill strategies."""

    def __init__(self) -> None:
        self._data: bytes = b""
        self._source: Optional[BinaryIO] = None

<<<<<<< HEAD
    def fill(self, source: BinaryIO) -> bytes:
        """Read the whole ``source`` into the buffer and return the bytes."""
        self._source = source
        self._data = source.read()
        return self._data
=======
    def fill_from_source(self, source: BinaryIO) -> None:
        """Attach ``source`` to this buffer. Does not read any bytes yet."""
        self._source = source

    def fill_chunk(self, chunk_size: int = DEFAULT_CHUNK_SIZE) -> bytes:
        """Read up to ``chunk_size`` bytes from the attached source.

        Returns ``b""`` once the source is exhausted. The read bytes are
        also appended to the buffer's accumulated data so that
        :meth:`bytes` can still return the full contents after a
        streamed parse.
        """
        ensure_positive(chunk_size, name="chunk_size")
        if self._source is None:
            raise RuntimeError("no source attached; call fill_from_source first")
        chunk = self._source.read(chunk_size)
        if chunk:
            self._data += chunk
        return chunk
>>>>>>> refactor/unified-buffer

    def bytes(self) -> bytes:
        """Return every byte the buffer has accumulated so far."""
        return self._data

    def reset(self) -> None:
        """Forget the attached source and drop accumulated bytes."""
        self._data = b""
        self._source = None

    def size(self) -> int:
        return len(self._data)
