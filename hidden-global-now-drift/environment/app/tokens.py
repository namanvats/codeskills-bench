"""Helpers that build :class:`SessionToken` instances."""

from datetime import datetime

from app.models import SessionToken


def issue_token(token_value: str, ttl_seconds: int) -> SessionToken:
    """Return a token whose ``issued_at`` is now."""
    return SessionToken(
        token=token_value,
        issued_at=datetime.now(),
        ttl_seconds=ttl_seconds,
    )
