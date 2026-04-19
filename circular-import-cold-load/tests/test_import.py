"""Verifier tests for the circular-import task.

If the import cycle between ``app.greeter`` and ``app.formatter`` is
not resolved, test collection fails at the first import statement and
every test below errors out.
"""

import subprocess
import sys

import pytest

from app.formatter import combine, combine_list
from app.greeter import HEADER, greet, greet_all
from app.main import run


# ---------------------------------------------------------------------------
# Cold-start import via subprocess
# ---------------------------------------------------------------------------


def test_fresh_process_can_import_app_main():
    result = subprocess.run(
        [sys.executable, "-c", "from app.main import run; print(run('alice'))"],
        capture_output=True,
        text=True,
        cwd="/app",
    )
    assert result.returncode == 0, result.stderr
    assert "prefix:hello:alice" in result.stdout


def test_fresh_process_can_import_greeter_alone():
    result = subprocess.run(
        [sys.executable, "-c", "from app.greeter import HEADER, greet; print(HEADER)"],
        capture_output=True,
        text=True,
        cwd="/app",
    )
    assert result.returncode == 0, result.stderr
    assert "prefix" in result.stdout


def test_fresh_process_can_import_formatter_alone():
    result = subprocess.run(
        [sys.executable, "-c", "from app.formatter import combine; print(combine('a', 'b'))"],
        capture_output=True,
        text=True,
        cwd="/app",
    )
    assert result.returncode == 0, result.stderr


# ---------------------------------------------------------------------------
# Direct behaviour
# ---------------------------------------------------------------------------


def test_greet_returns_prefixed_string():
    assert greet("alice") == "prefix:hello:alice"


def test_greet_formal_mood():
    assert greet("bob", mood="formal") == "prefix:greetings:bob"


def test_greet_warm_mood():
    assert greet("carol", mood="warm") == "prefix:hey:carol"


def test_combine_uses_header():
    assert combine("yo", "dave") == f"{HEADER}:yo:dave"


def test_greet_all():
    assert greet_all(["a", "b", "c"]) == [
        "prefix:hello:a",
        "prefix:hello:b",
        "prefix:hello:c",
    ]


def test_combine_list():
    assert combine_list("hi", ["a", "b"]) == ["prefix:hi:a", "prefix:hi:b"]


def test_header_is_exposed_on_greeter_module():
    import app.greeter as greeter

    assert greeter.HEADER == "prefix"


def test_run_entry_point():
    assert run("world") == "prefix:hello:world"


# ---------------------------------------------------------------------------
# Import order independence
# ---------------------------------------------------------------------------


def test_import_formatter_before_greeter_works():
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            "from app.formatter import combine; from app.greeter import greet; print(greet('ivy'))",
        ],
        capture_output=True,
        text=True,
        cwd="/app",
    )
    assert result.returncode == 0, result.stderr
    assert "prefix:hello:ivy" in result.stdout


def test_import_greeter_before_formatter_works():
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            "from app.greeter import greet; from app.formatter import combine; print(combine('x', 'y'))",
        ],
        capture_output=True,
        text=True,
        cwd="/app",
    )
    assert result.returncode == 0, result.stderr
    assert "prefix:x:y" in result.stdout
