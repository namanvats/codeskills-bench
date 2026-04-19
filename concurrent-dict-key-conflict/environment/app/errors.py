"""Exception types raised by the retry subsystem."""


class RetryError(Exception):
    """Base class for retry-config failures."""


class BadRetryConfig(RetryError):
    """Raised when a config value is of the wrong shape or out of range."""


class DeprecatedKey(RetryError):
    """Raised when legacy code touches a key that was split."""
