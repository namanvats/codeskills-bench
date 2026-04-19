class MailerError(Exception):
    pass


class InvalidAddress(MailerError):
    pass
