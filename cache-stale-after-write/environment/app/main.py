"""Integration entry point."""

from app.service import UserService


def build_default_service(ttl_seconds: float = 60.0) -> UserService:
    return UserService(ttl_seconds=ttl_seconds)
