"""Per-request middleware.

These hooks are *not* the reason the app is broken. They register
correctly under Flask 3.x. Use them as a reference pattern when
restoring the first-request hook in :mod:`app.hooks`.
"""

from flask import Flask, request

from app.audit import record_request


def register_middleware(app: Flask) -> None:
    @app.before_request
    def _trace_request() -> None:
        record_request(request.path)
