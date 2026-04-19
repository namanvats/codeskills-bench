"""Shape validators for retry-config values."""

from app.errors import BadRetryConfig


_ADAPTIVE_REQUIRED = frozenset({"max_attempts", "backoff", "jitter"})
_ADAPTIVE_BACKOFFS = frozenset({"linear", "exponential", "fixed"})


def ensure_int_in_range(value, *, low: int, high: int, name: str) -> int:
    if not isinstance(value, int) or isinstance(value, bool):
        raise BadRetryConfig(f"{name} must be an int, got {type(value).__name__}")
    if not (low <= value <= high):
        raise BadRetryConfig(f"{name}={value} outside [{low}, {high}]")
    return value


def ensure_adaptive_policy(value) -> dict:
    if not isinstance(value, dict):
        raise BadRetryConfig(
            f"adaptive policy must be a dict, got {type(value).__name__}"
        )
    missing = _ADAPTIVE_REQUIRED - value.keys()
    if missing:
        raise BadRetryConfig(f"adaptive policy missing keys: {sorted(missing)}")
    if value["backoff"] not in _ADAPTIVE_BACKOFFS:
        raise BadRetryConfig(f"unknown backoff: {value['backoff']!r}")
    ensure_int_in_range(value["max_attempts"], low=1, high=50, name="max_attempts")
    jitter = value["jitter"]
    if not isinstance(jitter, (int, float)) or not (0 <= jitter <= 1):
        raise BadRetryConfig(f"jitter must be in [0, 1], got {jitter!r}")
    return value
