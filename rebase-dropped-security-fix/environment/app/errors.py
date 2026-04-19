"""Exception types raised by the downloader subsystem."""


class DownloaderError(Exception):
    """Base class for downloader failures."""


class UnsafeDestination(DownloaderError):
    """Raised when a destination path escapes the configured downloads root."""


class FetchFailed(DownloaderError):
    """Raised when the content fetcher cannot produce bytes for a URL."""
