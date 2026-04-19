"""Exception types raised by the notification subsystem."""


class NotificationError(Exception):
    """Base class for notification-related errors."""


class UnknownGroup(NotificationError):
    """Raised when a caller references a group that was never registered."""


class DuplicateHook(NotificationError):
    """Raised when the same hook name is registered twice."""
