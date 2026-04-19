"""Session token issuance."""

from dataclasses import dataclass
from datetime import datetime, timedelta


@dataclass
class Token:
    value: str
    issued_at: datetime
    ttl_seconds: int


def issue_token(value: str, ttl_seconds: int = 60) -> Token:
    return Token(value=value, issued_at=datetime.utcnow(), ttl_seconds=ttl_seconds)


def is_expired(token: Token) -> bool:
    expiry = token.issued_at + timedelta(seconds=token.ttl_seconds)
    return datetime.utcnow() >= expiry
