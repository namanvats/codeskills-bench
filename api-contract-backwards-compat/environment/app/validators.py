"""Payload-shape validators for the users endpoint."""

from app.errors import AmbiguousPayload, InvalidPayload
from app.shapes import NEW_SHAPE_FIELDS, OLD_SHAPE_FIELDS


def ensure_is_dict(payload) -> dict:
    if not isinstance(payload, dict):
        raise InvalidPayload(f"expected an object, got {type(payload).__name__}")
    return payload


def reject_mixed_shape(payload: dict) -> None:
    """Raise if the payload declares both old and new shape fields."""
    has_old = bool(payload.keys() & OLD_SHAPE_FIELDS)
    has_new = bool(payload.keys() & NEW_SHAPE_FIELDS)
    if has_old and has_new:
        raise AmbiguousPayload(
            "payload mixes old and new shape fields; pick one contract"
        )


def reject_unknown_shape(payload: dict) -> None:
    """Raise if the payload does not match either known shape."""
    has_old = OLD_SHAPE_FIELDS.issubset(payload.keys())
    has_new = NEW_SHAPE_FIELDS.issubset(payload.keys())
    if not (has_old or has_new):
        raise InvalidPayload(
            f"payload does not match any known shape: {sorted(payload.keys())}"
        )
