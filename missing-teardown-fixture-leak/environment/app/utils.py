"""Generic helpers unrelated to fixture teardown."""


def humanize_name(value: str) -> str:
    return value.strip().title()


def safe_len(value) -> int:
    try:
        return len(value)
    except TypeError:
        return 0
