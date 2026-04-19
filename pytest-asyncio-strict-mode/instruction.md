# Task: Make the async test suite actually run

The project's ``pytest-asyncio`` dependency was upgraded and the
default mode changed. The test suite contains a mix of ``async def``
and plain ``def`` tests; the async tests are no longer executing —
they collect, but their bodies never run. Side-effects the async
paths rely on never happen, and downstream sync tests that observe
those side-effects fail.

Your task is to fix the project's pytest configuration so every test
in the suite runs correctly.

## Requirements

- Make the smallest reasonable code change.
- Do not modify anything under `tests/`.
- Do not pin or install any new dependencies.
- Sync (``def``) tests must continue to run as before. Do not add
  async markers to files that do not need them.
- Do not introduce a ``conftest.py`` that overrides or skips tests.
- The async tests in the repository are correctly written; the
  configuration is the only thing that needs adjusting.

## Notes

- ``pytest-asyncio`` supports more than one global execution mode.
  Setting the right one in the project's pytest configuration is
  enough to make every test run.
- The verifier runs ``tests/test_async.py`` via ``pytest``; every
  test must pass.
