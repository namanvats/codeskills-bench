"""First-request initialization hook.

The hook runs a one-time startup audit record the first time the app
serves a request. The decorator used below (``@app.before_first_request``)
was removed in Flask 3.x — it worked cleanly in 2.x but raises on
registration now.
"""

from flask import Flask

from app.audit import record_startup


def register_hooks(app: Flask) -> None:
    """Register the one-time startup hook on ``app``."""

    @app.before_first_request
    def _initialize_audit() -> None:
        record_startup(app.config.get("SERVICE_NAME", "unknown"))
