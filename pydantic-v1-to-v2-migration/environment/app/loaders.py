"""Helpers that convert raw dicts into typed models."""

from typing import Any, Dict

from app.errors import BadUserPayload
from app.models import Team, User


def user_from_dict(payload: Dict[str, Any]) -> User:
    try:
        return User.model_validate(payload)
    except Exception as exc:
        raise BadUserPayload(str(exc)) from exc


def team_from_dict(payload: Dict[str, Any]) -> Team:
    try:
        return Team.model_validate(payload)
    except Exception as exc:
        raise BadUserPayload(str(exc)) from exc
