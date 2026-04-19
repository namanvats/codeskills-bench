"""Integration entry point."""

from app.parser import extract_messages


def count_messages(text: str) -> int:
    return len(extract_messages(text))
