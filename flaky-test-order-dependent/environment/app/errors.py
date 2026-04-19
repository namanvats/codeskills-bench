"""Exception types raised by the profile layer."""


class ProfileError(Exception):
    """Base class for profile-related errors."""


class ProfileNotFound(ProfileError):
    """Raised when a requested profile name is not defined."""


class DuplicateProfile(ProfileError):
    """Raised when a new profile is defined over an existing name."""
