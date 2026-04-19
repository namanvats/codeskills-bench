"""Miscellaneous helpers used by the application."""

from typing import Any, Dict, Iterable


def select_keys(payload: Dict[str, Any], keys: Iterable[str]) -> Dict[str, Any]:
    """Return a new dict containing only ``keys`` from ``payload``."""
    return {k: payload[k] for k in keys if k in payload}


def model_to_json_safe(model) -> dict:
    """Return a JSON-serialisable dict representation of a pydantic model."""
    return model.model_dump(mode="json")
