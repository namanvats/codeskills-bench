"""Structural validators used by the parser's public entry points."""


def ensure_bytes(data) -> bytes:
    """Coerce ``data`` to ``bytes`` or raise ``TypeError``."""
    if isinstance(data, bytes):
        return data
    if isinstance(data, str):
        return data.encode("utf-8")
    raise TypeError(f"expected bytes or str, got {type(data).__name__}")


def ensure_positive(value: int, *, name: str) -> int:
    if not isinstance(value, int) or value <= 0:
        raise ValueError(f"{name} must be a positive int, got {value!r}")
    return value
