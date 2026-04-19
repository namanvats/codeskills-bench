#!/bin/bash
set -e

python - <<'PY'
from pathlib import Path

# Extract the shared HEADER constant to a neutral module.
Path("/app/app/constants.py").write_text('''"""Shared constants that other modules import."""

HEADER = "prefix"
''')

# formatter imports from constants, not from greeter.
Path("/app/app/formatter.py").write_text('''"""Formatter module."""

from app.constants import HEADER


def combine(word: str, name: str) -> str:
    return f"{HEADER}:{word}:{name}"


def combine_list(word: str, names: list) -> list:
    return [combine(word, name) for name in names]
''')

# greeter re-exports HEADER so existing callers still get it.
Path("/app/app/greeter.py").write_text('''"""Greeter module."""

from app.constants import HEADER
from app.formatter import combine


def greet(name: str, mood: str = "neutral") -> str:
    word = {"neutral": "hello", "warm": "hey", "formal": "greetings"}[mood]
    return combine(word, name)


def greet_all(names: list) -> list:
    return [greet(name) for name in names]
''')
PY
