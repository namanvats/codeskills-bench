"""Internal user model.

The stored user representation is deliberately shape-agnostic — the
fields here are what the application knows about a user, independent
of which wire shape is currently being served.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class User:
    """The canonical user record stored in the service."""

    internal_id: int
    display_name: str
    role: str


_USERS = {
    1: User(internal_id=1, display_name="alice", role="admin"),
    2: User(internal_id=2, display_name="bob", role="editor"),
    3: User(internal_id=3, display_name="cat", role="viewer"),
    42: User(internal_id=42, display_name="dora", role="service"),
}


def get_user(internal_id: int) -> User:
    from app.errors import UserNotFound

    if internal_id not in _USERS:
        raise UserNotFound(f"no user with id={internal_id}")
    return _USERS[internal_id]


def known_user_ids() -> list:
    return list(_USERS.keys())
