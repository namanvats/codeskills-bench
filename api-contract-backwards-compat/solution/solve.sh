#!/bin/bash
set -e

python - <<'PY'
from pathlib import Path

Path("/app/app/endpoint.py").write_text('''"""Users endpoint with dual-shape support."""

from typing import Any, Dict

from app.shapes import (
    NEW_SHAPE_FIELDS,
    OLD_SHAPE_FIELDS,
    internal_from_uid,
    new_shape_response,
    old_shape_response,
)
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

    if NEW_SHAPE_FIELDS.issubset(payload.keys()):
        internal_id = internal_from_uid(payload["uid"])
        user = get_user(internal_id)
        return new_shape_response(user)

    # Old shape: {"id": int, "name": str}.
    internal_id = payload["id"]
    user = get_user(internal_id)
    return old_shape_response(user)
''')
PY
