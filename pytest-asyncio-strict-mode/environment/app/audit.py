"""Process-wide audit log used by async test paths."""

from typing import List


_LOG: List[str] = []


def record(entry: str) -> None:
    _LOG.append(entry)


def snapshot() -> List[str]:
    return list(_LOG)


def reset() -> None:
    _LOG.clear()
