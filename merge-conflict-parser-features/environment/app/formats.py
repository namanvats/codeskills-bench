"""Format detection and low-level decoders.

This module is format-aware but buffer-agnostic: it takes ``bytes``
already accumulated by the :mod:`app.buffer` layer and turns them
into :class:`app.models.Record` objects.
"""

import csv
import io
import json
from typing import List

from app.errors import UnknownFormat
from app.models import Record


def detect_format(payload: bytes) -> str:
    """Return ``'json'`` or ``'csv'`` based on the first non-whitespace byte."""
    stripped = payload.lstrip()
    if not stripped:
        raise UnknownFormat("empty payload")
    first = stripped[:1]
    if first in (b"[", b"{"):
        return "json"
    if b"," in stripped[:256] or b"\n" in stripped[:256]:
        return "csv"
    raise UnknownFormat(f"cannot detect format from {payload[:32]!r}")


def decode_json(payload: bytes) -> List[Record]:
    data = json.loads(payload.decode("utf-8"))
    if isinstance(data, dict):
        data = [data]
    return [Record(index=i, fields=dict(row)) for i, row in enumerate(data)]


def decode_csv(payload: bytes) -> List[Record]:
    stream = io.StringIO(payload.decode("utf-8"))
    reader = csv.DictReader(stream)
    return [Record(index=i, fields=dict(row)) for i, row in enumerate(reader)]


def decode(payload: bytes, fmt: str) -> List[Record]:
    if fmt == "json":
        return decode_json(payload)
    if fmt == "csv":
        return decode_csv(payload)
    raise UnknownFormat(f"unsupported format: {fmt!r}")
