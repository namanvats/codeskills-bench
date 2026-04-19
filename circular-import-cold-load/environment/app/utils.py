"""Generic helpers."""


def titlecase(value: str) -> str:
    return value.title()


def is_blank(value: str) -> bool:
    return value.strip() == ""
