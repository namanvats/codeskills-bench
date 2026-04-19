"""App factory used by tests and by the main entry point."""

from flask import Flask

from app.config import DEFAULT_CONFIG
from app.hooks import register_hooks
from app.middleware import register_middleware
from app.routes import register_routes


def create_app(**overrides) -> Flask:
    app = Flask(__name__)
    app.config.update(DEFAULT_CONFIG)
    app.config.update(overrides)

    register_middleware(app)
    register_hooks(app)
    register_routes(app)

    return app
