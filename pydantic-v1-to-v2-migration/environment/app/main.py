"""Integration entry point."""

from app.loaders import team_from_dict, user_from_dict
from app.models import Team, User
from app.settings import AppSettings, load_settings


def bootstrap() -> AppSettings:
    """Return the live :class:`AppSettings`."""
    return load_settings()
