#!/bin/bash
set -e

python - <<'PY'
from pathlib import Path

path = Path("/app/app/subscribers.py")
text = path.read_text()

old = """        self.name = name
        self.subscribers = subscribers
"""
new = """        self.name = name
        self.subscribers = list(subscribers)
"""

if old not in text:
    raise SystemExit("Expected buggy block not found in app/subscribers.py")

path.write_text(text.replace(old, new))
PY
