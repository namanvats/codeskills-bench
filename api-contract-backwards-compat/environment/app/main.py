"""HTTP-dispatch integration layer."""

from typing import Any, Dict

from app.endpoint import handle_get_user


def dispatch(method: str, path: str, payload: Any) -> Dict[str, Any]:
    """Route a request to the correct endpoint function."""
    if method == "POST" and path == "/users/lookup":
        return handle_get_user(payload)
    raise ValueError(f"no handler for {method} {path}")
