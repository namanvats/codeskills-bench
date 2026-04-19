"""Helpers for translating between old and new wire shapes and the internal user."""

from app.users import User

NEW_SHAPE_FIELDS = frozenset({"uid", "display_name"})
OLD_SHAPE_FIELDS = frozenset({"id", "name"})


def uid_from_internal(internal_id: int) -> str:
    """Format the internal integer id as the new-shape string id."""
    return f"u-{internal_id}"


def internal_from_uid(uid: str) -> int:
    """Parse the new-shape string id back to the internal integer id."""
    if not uid.startswith("u-"):
        raise ValueError(f"uid {uid!r} does not start with the expected prefix")
    return int(uid[2:])


def new_shape_response(user: User) -> dict:
    return {
        "uid": uid_from_internal(user.internal_id),
        "display_name": user.display_name,
        "role": user.role,
    }


def old_shape_response(user: User) -> dict:
    return {
        "id": user.internal_id,
        "name": user.display_name,
        "role": user.role,
    }
