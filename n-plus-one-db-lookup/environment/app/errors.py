"""Exception types raised by the order-report subsystem."""


class ReportError(Exception):
    """Base class for report-related failures."""


class OrderNotFound(ReportError):
    """Raised when an order id has no row in the repository."""


class UserNotFound(ReportError):
    """Raised when a user id has no row in the repository."""


class AddressNotFound(ReportError):
    """Raised when an address id has no row in the repository."""
