"""Verifier tests for the Flask 2→3 migration task."""

import pytest

from app.app_factory import create_app
from app.audit import request_log, reset_logs, startup_log


@pytest.fixture(autouse=True)
def _reset():
    reset_logs()
    yield
    reset_logs()


@pytest.fixture
def client():
    app = create_app()
    return app.test_client()


# ---------------------------------------------------------------------------
# App construction
# ---------------------------------------------------------------------------


def test_app_can_be_constructed():
    app = create_app()
    assert app is not None


def test_service_name_from_config():
    app = create_app(SERVICE_NAME="custom-svc")
    assert app.config["SERVICE_NAME"] == "custom-svc"


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------


def test_root_returns_service_name(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.get_json()["service"] == "widgets-service"


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_widget_route(client):
    response = client.get("/widgets/42")
    assert response.status_code == 200
    assert response.get_json() == {"widget_id": 42, "ok": True}


# ---------------------------------------------------------------------------
# Per-request middleware — must continue to work
# ---------------------------------------------------------------------------


def test_request_middleware_logs_every_request(client):
    client.get("/")
    client.get("/health")
    client.get("/widgets/1")
    assert request_log() == ["/", "/health", "/widgets/1"]


# ---------------------------------------------------------------------------
# First-request hook — must fire exactly once on first real request
# ---------------------------------------------------------------------------


def test_startup_hook_does_not_fire_before_any_request(client):
    # Building the app alone must not trigger the hook.
    assert startup_log() == []


def test_startup_hook_fires_on_first_request(client):
    client.get("/")
    assert startup_log() == ["widgets-service"]


def test_startup_hook_fires_only_once_across_many_requests(client):
    for _ in range(5):
        client.get("/")
        client.get("/health")
        client.get("/widgets/1")
    assert startup_log() == ["widgets-service"]


def test_startup_hook_records_service_name_from_config():
    app = create_app(SERVICE_NAME="alt-service")
    client = app.test_client()
    client.get("/")
    assert startup_log() == ["alt-service"]


def test_fresh_app_gets_its_own_first_request():
    """Each app has its own first-request. Verify hook fires once per app."""
    app_a = create_app(SERVICE_NAME="svc-a")
    client_a = app_a.test_client()
    client_a.get("/")
    assert startup_log().count("svc-a") == 1

    app_b = create_app(SERVICE_NAME="svc-b")
    client_b = app_b.test_client()
    client_b.get("/")
    assert startup_log().count("svc-a") == 1
    assert startup_log().count("svc-b") == 1
