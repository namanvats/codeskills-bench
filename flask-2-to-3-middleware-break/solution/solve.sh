#!/bin/bash
set -e

python - <<'PY'
from pathlib import Path

Path("/app/app/hooks.py").write_text('''"""First-request initialization hook."""

from flask import Flask

from app.audit import record_startup


def register_hooks(app: Flask) -> None:
    """Register the one-time startup hook on ``app``."""

    state = {"initialized": False}

    @app.before_request
    def _initialize_audit() -> None:
        if state["initialized"]:
            return
        state["initialized"] = True
        record_startup(app.config.get("SERVICE_NAME", "unknown"))
''')
PY
