#!/bin/bash
set -e

python - <<'PY'
from pathlib import Path

path = Path("/app/app/profiles.py")
text = path.read_text()

old_import = "from typing import Optional\n\nfrom app.defaults import DEFAULT_PROFILES"
new_import = "from copy import deepcopy\nfrom typing import Optional\n\nfrom app.defaults import DEFAULT_PROFILES"

old_return = """    cached = _CACHE.get(name)
    if cached is None:
        cached = _compose(name)
        _CACHE[name] = cached
    return cached
"""
new_return = """    cached = _CACHE.get(name)
    if cached is None:
        cached = _compose(name)
        _CACHE[name] = cached
    return deepcopy(cached)
"""

if old_import not in text:
    raise SystemExit("Expected import block not found in app/profiles.py")
if old_return not in text:
    raise SystemExit("Expected return block not found in app/profiles.py")

text = text.replace(old_import, new_import)
text = text.replace(old_return, new_return)
path.write_text(text)
PY
