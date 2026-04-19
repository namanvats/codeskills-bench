"""Verifier tests for the config-default-precedence task.

These tests exercise three layers of the public contract:

  1. The :func:`app.config.load_settings` wrapper.
  2. The pure precedence rule in :func:`app.merger.merge_with_precedence`.
  3. The file-loader path :func:`app.loaders.settings_from_file`.

A correct fix must satisfy all three. A fix that repairs only the wrapper
or only one path will fail at least one test in this module.
"""

import json

import pytest

from app.config import DEFAULTS, load_settings
from app.defaults import read_env_overrides
from app.loaders import settings_from_file
from app.main import run_app
from app.merger import merge_with_precedence


# ---------------------------------------------------------------------------
# 1. Defaults + env behaviour (no user_config)
# ---------------------------------------------------------------------------


def test_defaults_apply(monkeypatch):
    monkeypatch.delenv("APP_TIMEOUT", raising=False)
    monkeypatch.delenv("APP_RETRIES", raising=False)
    monkeypatch.delenv("APP_MODE", raising=False)

    settings = load_settings()
    assert settings == {"timeout": 30, "retries": 2, "mode": "safe"}


def test_environment_overrides_defaults(monkeypatch):
    monkeypatch.setenv("APP_TIMEOUT", "50")
    monkeypatch.setenv("APP_RETRIES", "9")
    monkeypatch.setenv("APP_MODE", "fast")

    settings = load_settings()
    assert settings == {"timeout": 50, "retries": 9, "mode": "fast"}


# ---------------------------------------------------------------------------
# 2. User config precedence — the core behaviour under test
# ---------------------------------------------------------------------------


def test_user_config_overrides_environment_partial(monkeypatch):
    monkeypatch.setenv("APP_TIMEOUT", "50")
    monkeypatch.setenv("APP_RETRIES", "9")
    monkeypatch.setenv("APP_MODE", "fast")

    settings = load_settings({"timeout": 10, "mode": "debug"})

    assert settings == {"timeout": 10, "retries": 9, "mode": "debug"}


def test_user_config_fully_overrides_env_for_all_keys(monkeypatch):
    monkeypatch.setenv("APP_TIMEOUT", "50")
    monkeypatch.setenv("APP_RETRIES", "9")
    monkeypatch.setenv("APP_MODE", "fast")

    settings = load_settings({"timeout": 10, "retries": 1, "mode": "debug"})

    assert settings == {"timeout": 10, "retries": 1, "mode": "debug"}


def test_user_config_accepts_extension_keys(monkeypatch):
    """Keys not in DEFAULTS must still flow through unchanged."""
    monkeypatch.delenv("APP_TIMEOUT", raising=False)
    monkeypatch.delenv("APP_RETRIES", raising=False)
    monkeypatch.delenv("APP_MODE", raising=False)

    settings = load_settings({"feature_flag": True, "region": "us-east-1"})

    assert settings["feature_flag"] is True
    assert settings["region"] == "us-east-1"
    assert settings["timeout"] == 30
    assert settings["retries"] == 2
    assert settings["mode"] == "safe"


def test_env_still_overrides_defaults_when_user_only_touches_one_key(monkeypatch):
    """Keys the user did NOT set must still receive env overrides over defaults.

    This catches a naive "fix" that ignores env whenever user_config is present.
    """
    monkeypatch.setenv("APP_TIMEOUT", "77")
    monkeypatch.setenv("APP_RETRIES", "5")
    monkeypatch.setenv("APP_MODE", "fast")

    settings = load_settings({"timeout": 10})

    assert settings["timeout"] == 10     # user wins over env
    assert settings["retries"] == 5      # env wins over defaults (user didn't set)
    assert settings["mode"] == "fast"    # env wins over defaults (user didn't set)


# ---------------------------------------------------------------------------
# 3. The pure merge rule — a fix must live here, not just in the wrapper
# ---------------------------------------------------------------------------


def test_merger_direct_respects_precedence():
    """Unit-test the precedence function without going through load_settings.

    A fix that only patches load_settings (for example by re-applying
    user_config at the end) will leave merge_with_precedence broken and
    fail this test.
    """
    defaults = {"timeout": 30, "retries": 2, "mode": "safe"}
    env = {"timeout": 50, "retries": 9, "mode": "fast"}
    user = {"timeout": 10, "mode": "debug"}

    result = merge_with_precedence(defaults, env, user)

    assert result == {"timeout": 10, "retries": 9, "mode": "debug"}


def test_merger_handles_none_user_config():
    defaults = {"timeout": 30, "mode": "safe"}
    env = {"mode": "fast"}

    result = merge_with_precedence(defaults, env, None)

    assert result == {"timeout": 30, "mode": "fast"}


def test_merger_preserves_extension_keys_from_user():
    defaults = {"timeout": 30}
    env = {"timeout": 50}
    user = {"region": "eu-west-2"}

    result = merge_with_precedence(defaults, env, user)

    assert result == {"timeout": 50, "region": "eu-west-2"}


# ---------------------------------------------------------------------------
# 4. Loader path — ensures the fix covers file-driven configs
# ---------------------------------------------------------------------------


def test_settings_from_file_respects_precedence(monkeypatch, tmp_path):
    cfg_path = tmp_path / "user.json"
    cfg_path.write_text(json.dumps({"timeout": 99, "mode": "debug"}))

    monkeypatch.setenv("APP_TIMEOUT", "50")
    monkeypatch.setenv("APP_RETRIES", "9")
    monkeypatch.setenv("APP_MODE", "fast")

    settings = settings_from_file(cfg_path)

    assert settings["timeout"] == 99
    assert settings["mode"] == "debug"
    assert settings["retries"] == 9


# ---------------------------------------------------------------------------
# 5. Invariants — catch over-edits and mutation bugs
# ---------------------------------------------------------------------------


def test_defaults_dict_not_mutated(monkeypatch):
    """Repeated calls must not mutate the module-level DEFAULTS."""
    monkeypatch.setenv("APP_TIMEOUT", "77")
    monkeypatch.setenv("APP_RETRIES", "5")
    monkeypatch.setenv("APP_MODE", "fast")

    for _ in range(3):
        load_settings({"timeout": 1, "retries": 1, "mode": "debug"})

    assert DEFAULTS == {"timeout": 30, "retries": 2, "mode": "safe"}


def test_load_settings_does_not_mutate_user_config(monkeypatch):
    """The user must be able to reuse their dict across calls."""
    monkeypatch.setenv("APP_TIMEOUT", "50")

    user = {"timeout": 10, "mode": "debug"}
    original = dict(user)

    load_settings(user)
    load_settings(user)

    assert user == original


def test_read_env_overrides_returns_empty_when_unset(monkeypatch):
    """Env reader contract must not silently drop valid values."""
    monkeypatch.delenv("APP_TIMEOUT", raising=False)
    monkeypatch.delenv("APP_RETRIES", raising=False)
    monkeypatch.delenv("APP_MODE", raising=False)

    assert read_env_overrides() == {}


# ---------------------------------------------------------------------------
# 6. End-to-end integration check
# ---------------------------------------------------------------------------


def test_run_app_uses_final_merged_settings(monkeypatch):
    monkeypatch.setenv("APP_TIMEOUT", "40")
    monkeypatch.setenv("APP_RETRIES", "7")
    monkeypatch.setenv("APP_MODE", "fast")

    result = run_app({"mode": "debug"})

    assert result == "debug:40:7"


def test_run_app_with_full_user_override(monkeypatch):
    monkeypatch.setenv("APP_TIMEOUT", "40")
    monkeypatch.setenv("APP_RETRIES", "7")
    monkeypatch.setenv("APP_MODE", "fast")

    result = run_app({"timeout": 1, "retries": 2, "mode": "debug"})

    assert result == "debug:1:2"
