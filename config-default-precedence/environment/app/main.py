"""Thin application entry point used by the integration tests."""

from app.config import load_settings
from app.env import describe_env


def run_app(user_config: dict | None = None) -> str:
    """Resolve settings and return a compact ``mode:timeout:retries`` string."""
    settings = load_settings(user_config)
    return f"{settings['mode']}:{settings['timeout']}:{settings['retries']}"


def diagnostics() -> str:
    """Return a human-readable dump of the current ``APP_*`` environment."""
    return describe_env()
