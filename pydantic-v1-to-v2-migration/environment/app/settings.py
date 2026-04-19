"""Application settings loaded from environment variables.

This module is the remaining blocker for the v1 → v2 migration: it
still imports ``BaseSettings`` from the location it lived in under
Pydantic v1. Pydantic v2 moved that class out of the main ``pydantic``
package into a companion package. Until the import is updated, every
module that depends on :mod:`app.settings` fails to load.
"""

from pydantic import BaseSettings


class AppSettings(BaseSettings):
    """Top-level app configuration, seeded from env vars."""

    service_name: str = "config-service"
    max_retries: int = 3
    request_timeout: float = 30.0
    enable_audit: bool = True

    class Config:
        env_prefix = "APP_"


def load_settings() -> AppSettings:
    return AppSettings()
