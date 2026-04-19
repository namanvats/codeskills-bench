"""Verifier tests for the pydantic v1→v2 migration task."""

import pytest

from app.errors import BadUserPayload
from app.loaders import team_from_dict, user_from_dict
from app.main import bootstrap
from app.models import Address, Team, User
from app.settings import AppSettings, load_settings


# ---------------------------------------------------------------------------
# Module import smoke tests — every downstream test depends on these passing
# ---------------------------------------------------------------------------


def test_settings_module_imports():
    assert AppSettings is not None
    assert callable(load_settings)


def test_models_module_imports():
    assert User is not None
    assert Team is not None
    assert Address is not None


# ---------------------------------------------------------------------------
# AppSettings (BaseSettings) — env vars drive configuration
# ---------------------------------------------------------------------------


def test_app_settings_defaults(monkeypatch):
    monkeypatch.delenv("APP_SERVICE_NAME", raising=False)
    monkeypatch.delenv("APP_MAX_RETRIES", raising=False)

    settings = AppSettings()
    assert settings.service_name == "config-service"
    assert settings.max_retries == 3
    assert settings.request_timeout == 30.0
    assert settings.enable_audit is True


def test_app_settings_honours_env_prefix(monkeypatch):
    monkeypatch.setenv("APP_SERVICE_NAME", "override-svc")
    monkeypatch.setenv("APP_MAX_RETRIES", "7")
    monkeypatch.setenv("APP_REQUEST_TIMEOUT", "12.5")
    monkeypatch.setenv("APP_ENABLE_AUDIT", "false")

    settings = AppSettings()
    assert settings.service_name == "override-svc"
    assert settings.max_retries == 7
    assert settings.request_timeout == 12.5
    assert settings.enable_audit is False


def test_bootstrap_returns_app_settings():
    settings = bootstrap()
    assert isinstance(settings, AppSettings)


# ---------------------------------------------------------------------------
# BaseModel validators — must continue to fire under v2
# ---------------------------------------------------------------------------


def test_user_email_validator_accepts_valid_email():
    user = user_from_dict({"id": 1, "name": "alice", "email": " alice@example.com "})
    assert user.email == "alice@example.com"


def test_user_email_validator_rejects_missing_at():
    with pytest.raises(BadUserPayload):
        user_from_dict({"id": 1, "name": "alice", "email": "alice.example.com"})


def test_user_tags_validator_lowercases_each_item():
    user = user_from_dict(
        {"id": 1, "name": "b", "email": "b@example.com", "tags": ["Red", "Blue"]}
    )
    assert user.tags == ["red", "blue"]


def test_user_tags_validator_rejects_empty_tag():
    with pytest.raises(BadUserPayload):
        user_from_dict(
            {"id": 1, "name": "b", "email": "b@example.com", "tags": [""]}
        )


def test_team_name_validator_rejects_blank():
    with pytest.raises(BadUserPayload):
        team_from_dict({"name": "   ", "members": []})


# ---------------------------------------------------------------------------
# Nested models serialise through model_dump
# ---------------------------------------------------------------------------


def test_user_model_dump_shape():
    user = user_from_dict(
        {
            "id": 42,
            "name": "alice",
            "email": "alice@example.com",
            "tags": ["admin"],
            "address": {
                "line1": "1 Main",
                "city": "Springfield",
                "postal_code": "12345",
            },
        }
    )
    dumped = user.model_dump()
    assert dumped["id"] == 42
    assert dumped["email"] == "alice@example.com"
    assert dumped["tags"] == ["admin"]
    assert dumped["address"]["city"] == "Springfield"


def test_team_with_members_model_dump_shape():
    team = team_from_dict(
        {
            "name": "Platform",
            "members": [
                {"id": 1, "name": "a", "email": "a@example.com"},
                {"id": 2, "name": "b", "email": "B@EXAMPLE.com"},
            ],
        }
    )
    dumped = team.model_dump()
    assert dumped["name"] == "Platform"
    assert len(dumped["members"]) == 2
    assert dumped["members"][1]["email"] == "b@example.com"


# ---------------------------------------------------------------------------
# Schema export
# ---------------------------------------------------------------------------


def test_user_model_exposes_json_schema():
    schema = User.model_json_schema()
    assert schema["title"] == "User"
    assert "id" in schema["properties"]
    assert "email" in schema["properties"]


def test_team_schema_contains_nested_user_ref():
    schema = Team.model_json_schema()
    assert schema["title"] == "Team"
    assert "members" in schema["properties"]
