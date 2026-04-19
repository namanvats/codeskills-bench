"""Public log-parsing entry points."""

from typing import List

from app.patterns import MESSAGE_PATTERN, REQUEST_ID_PATTERN, TIMESTAMP_PATTERN


def extract_messages(text: str) -> List[str]:
    """Return the text inside every ``<msg>…</msg>`` pair, in order."""
    return MESSAGE_PATTERN.findall(text)


def extract_request_ids(text: str) -> List[str]:
    return REQUEST_ID_PATTERN.findall(text)


def extract_timestamps(text: str) -> List[str]:
    return TIMESTAMP_PATTERN.findall(text)
