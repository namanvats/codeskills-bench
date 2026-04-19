#!/bin/bash
set -e

python - <<'PY'
from pathlib import Path

path = Path("/app/app/settings.py")
text = path.read_text()

old = "from pydantic import BaseSettings"
new = "from pydantic_settings import BaseSettings"

if old not in text:
    raise SystemExit("Expected import not found")
path.write_text(text.replace(old, new))
PY
