"""Stateless sequence helpers used by several modules.

These helpers do not share any cache and do not perform pagination
themselves — they are generic slicing utilities that the paginator
consumes.
"""

from typing import Iterable, Iterator, List, Sequence, TypeVar

T = TypeVar("T")


def chunk_sequence(items: Sequence[T], size: int) -> List[List[T]]:
    """Split ``items`` into chunks of ``size``.

    The final chunk is returned even when it is smaller than ``size``.
    Returns an empty list when ``items`` is empty.
    """
    if size < 1:
        raise ValueError(f"chunk size must be >= 1, got {size}")
    return [list(items[i : i + size]) for i in range(0, len(items), size)]


def lazy_chunks(items: Iterable[T], size: int) -> Iterator[List[T]]:
    """Iterator variant of :func:`chunk_sequence` for streaming callers."""
    if size < 1:
        raise ValueError(f"chunk size must be >= 1, got {size}")
    buffer: List[T] = []
    for item in items:
        buffer.append(item)
        if len(buffer) == size:
            yield buffer
            buffer = []
    if buffer:
        yield buffer
