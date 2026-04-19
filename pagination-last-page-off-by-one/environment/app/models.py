"""Value types returned by the pagination layer."""

from dataclasses import dataclass, field
from typing import Generic, List, TypeVar

T = TypeVar("T")


@dataclass
class Page(Generic[T]):
    """A single slice of a paginated result set."""

    items: List[T] = field(default_factory=list)
    page: int = 1
    per_page: int = 20
    total: int = 0
    total_pages: int = 0
    has_more: bool = False


@dataclass
class PaginationParams:
    """Caller-supplied pagination inputs, after validation."""

    page: int
    per_page: int
