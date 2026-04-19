"""Exception types raised by the export subsystem."""


class ExportError(Exception):
    """Base class for export-related failures."""


class InvalidExportRequest(ExportError):
    """Raised when the request object is structurally invalid."""


class ExportTooLarge(ExportError):
    """Raised when a request would exceed :data:`MAX_EXPORT_ROWS`."""
