"""Standalone validation helpers shared across the package."""

import re


_EMAIL_PATTERN = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


def looks_like_email(value: str) -> bool:
    return bool(_EMAIL_PATTERN.match(value))


def normalize_postal_code(value: str) -> str:
    return value.replace(" ", "").upper()
