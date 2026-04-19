"""Value types shared across the parser modules."""

from dataclasses import dataclass, field
from typing import Any, Dict, List


@dataclass
class Record:
    """A single parsed record."""

    index: int
    fields: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {"index": self.index, **self.fields}


@dataclass
class ParseResult:
    """A full parse batch result."""

    records: List[Record] = field(default_factory=list)
    format: str = "json"

    def as_dicts(self) -> List[dict]:
        return [record.to_dict() for record in self.records]
