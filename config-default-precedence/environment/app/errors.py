"""Exception types raised by the configuration layer."""


class ConfigError(Exception):
    """Base class for configuration-related errors."""


class InvalidConfigSource(ConfigError):
    """Raised when a config source is of the wrong type (e.g. not a dict)."""


class UnknownSettingKey(ConfigError):
    """Raised when strict validation rejects a key not in :data:`DEFAULTS`."""
