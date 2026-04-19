#!/bin/bash
set -e

python - <<'PY'
from pathlib import Path

path = Path("/app/app/patterns.py")
text = path.read_text()
old = 'MESSAGE_PATTERN = re.compile(r"<msg>(.+)</msg>", re.DOTALL)'
new = 'MESSAGE_PATTERN = re.compile(r"<msg>(.+?)</msg>", re.DOTALL)'
if old not in text:
    raise SystemExit("Expected pattern not found")
path.write_text(text.replace(old, new))
PY
