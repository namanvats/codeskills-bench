#!/bin/bash
set -e

python - <<'PY'
from pathlib import Path

path = Path("/app/app/fixture_store.py")
text = path.read_text()

old = '''def clear_all() -> None:
    """Reset the fixture store to an empty state.

    TODO: restore the reset. The body was gutted during a refactor and
    no longer actually clears anything.
    """
    # intentionally left blank
    return
'''

new = '''def clear_all() -> None:
    """Reset the fixture store to an empty state."""
    if os.path.exists(FIXTURE_DB_PATH):
        os.remove(FIXTURE_DB_PATH)
'''

if old not in text:
    raise SystemExit("Expected clear_all body not found")
path.write_text(text.replace(old, new))
PY
