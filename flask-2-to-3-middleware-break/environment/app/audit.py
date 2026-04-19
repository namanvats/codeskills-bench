"""Process-wide audit log used by the first-request hook."""

from typing import List


_STARTUP_LOG: List[str] = []
_REQUEST_LOG: List[str] = []


def record_startup(service_name: str) -> None:
    """Record a single startup event. Called by the first-request hook."""
    _STARTUP_LOG.append(service_name)


def record_request(path: str) -> None:
    _REQUEST_LOG.append(path)


def startup_log() -> List[str]:
    return list(_STARTUP_LOG)


def request_log() -> List[str]:
    return list(_REQUEST_LOG)


def reset_logs() -> None:
    _STARTUP_LOG.clear()
    _REQUEST_LOG.clear()
