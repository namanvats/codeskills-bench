"""Repository exceptions."""


class RepositoryError(Exception):
    pass


class UserNotFound(RepositoryError):
    pass
