"""Exception types raised by the configuration layer."""


class ConfigError(Exception):
    """Base class for configuration errors."""


class BadUserPayload(ConfigError):
    """Raised when a user model fails validation."""
