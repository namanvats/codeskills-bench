"""Formatter module — defines :func:`combine`."""

from app.greeter import HEADER


def combine(word: str, name: str) -> str:
    """Produce ``f"{HEADER}:{word}:{name}"``."""
    return f"{HEADER}:{word}:{name}"


def combine_list(word: str, names: list) -> list:
    return [combine(word, name) for name in names]
