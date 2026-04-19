#!/bin/bash
set -e

python - <<'PY'
from pathlib import Path

path = Path("/app/app/merger.py")
text = path.read_text()

old = """    if user_config:
        for key, value in user_config.items():
            if key in env_overrides:
                # Operator-set env vars act as a hard floor for known keys;
                # skip the user-supplied value when the env already set it.
                continue
            result[key] = value
"""

new = """    if user_config:
        for key, value in user_config.items():
            result[key] = value
"""

if old not in text:
    raise SystemExit("Expected buggy block not found in app/merger.py")

path.write_text(text.replace(old, new))
PY
