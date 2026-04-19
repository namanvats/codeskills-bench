"""Cursor-based pagination for streaming endpoints.

This module implements a separate pagination model from
:mod:`app.paginator`. Callers that hold an opaque cursor token use the
cursor model; callers that want random access to numbered pages use
the offset-based paginator.

The two models share no state and should not be conflated. In
particular, :class:`PageCursor` does not care about total page counts
— it only advances through the underlying iterable.
"""

from dataclasses import dataclass, field
from typing import Iterator, List, Optional, Sequence, TypeVar

T = TypeVar("T")


@dataclass
class PageCursor:
    """An opaque cursor that advances through a sequence in slices."""

    items: Sequence
    per_page: int = 20
    _position: int = field(default=0, init=False)

    def has_next(self) -> bool:
        return self._position < len(self.items)

    def next(self) -> List:
        if not self.has_next():
            return []
        start = self._position
        end = start + self.per_page
        chunk = list(self.items[start:end])
        self._position = end
        return chunk

    def reset(self) -> None:
        self._position = 0

    def remaining(self) -> int:
        return max(0, len(self.items) - self._position)


def iterate_with_cursor(items: Sequence[T], per_page: int) -> Iterator[List[T]]:
    cursor = PageCursor(items=items, per_page=per_page)
    while cursor.has_next():
        yield cursor.next()
