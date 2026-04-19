"""Exception types raised by the parser."""


class ParseError(Exception):
    """Base class for parser failures."""


class UnknownFormat(ParseError):
    """Raised when the parser cannot determine the input format."""


class StreamingError(ParseError):
    """Raised when the streaming path hits an unrecoverable state."""
