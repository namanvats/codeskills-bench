"""Users endpoint.

The public entry point :func:`handle_get_user` receives a request
payload, looks up the corresponding user, and returns a response
payload. It is called by the HTTP dispatch layer for every request to
``GET /users/{id}`` and ``POST /users/lookup``.

The endpoint currently only speaks the new wire shape. Old-shape
callers (fields ``id`` and ``name``) fail validation.
"""

from typing import Any, Dict

from app.errors import InvalidPayload
from app.shapes import internal_from_uid, new_shape_response
from app.users import get_user
from app.validators import (
    ensure_is_dict,
    reject_mixed_shape,
    reject_unknown_shape,
)


def handle_get_user(payload: Any) -> Dict[str, Any]:
    """Return a response payload for the requested user."""
    payload = ensure_is_dict(payload)
    reject_mixed_shape(payload)
    reject_unknown_shape(payload)

    uid = payload["uid"]
    internal_id = internal_from_uid(uid)
    user = get_user(internal_id)
    return new_shape_response(user)
