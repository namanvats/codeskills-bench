"""Integration entry point for downstream callers."""

from typing import BinaryIO, Iterator, Optional, Union

from app.models import ParseResult, Record
from app.parser import parse
from app.streaming import parse_streaming


def parse_anything(
    source: Union[bytes, str, BinaryIO],
    fmt: Optional[str] = None,
) -> ParseResult:
    """Dispatch to the batch or streaming path based on the source type."""
    if isinstance(source, (bytes, str)):
        return parse(source, fmt=fmt)
    records = list(parse_streaming(source, fmt=fmt))
    resolved = fmt or (records[0].fields and "json") or "json"
    return ParseResult(records=records, format=resolved)
