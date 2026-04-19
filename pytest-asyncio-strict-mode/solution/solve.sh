#!/bin/bash
set -e

python - <<'PY'
from pathlib import Path

path = Path("/app/pyproject.toml")
text = path.read_text()
old = 'asyncio_mode = "strict"'
new = 'asyncio_mode = "auto"'
if old not in text:
    raise SystemExit("Expected asyncio_mode = \"strict\" not found")
path.write_text(text.replace(old, new))
PY
