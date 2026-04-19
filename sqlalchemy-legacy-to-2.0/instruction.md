# Task: Finish the SQLAlchemy 2.0 migration

The service's SQLAlchemy dependency was upgraded from 1.4 to 2.0. The
ORM code still works, but the reporting helpers that used the legacy
``engine.execute(raw_sql)`` pattern now raise ``AttributeError`` at
runtime because 2.0 removed that method.

Your task is to port the reporting helpers onto a SQLAlchemy-2.0-safe
API so the tests pass again.

## Requirements

- Make the smallest reasonable code change.
- Do not modify anything under `tests/`.
- Do not pin or install any new dependencies.
- Do not change public class names or public method signatures.
- Wrap raw SQL in ``sqlalchemy.text(...)`` — do not pass raw strings.
- Return types and result shapes must match what the 1.4 code was
  returning (integers stay integers, rows stay row-like).
- Keep result ordering stable across calls.
- Continue to work against the in-memory SQLite engine the tests
  build.

## Notes

- Look at how the ORM-facing code uses the session to see a pattern
  you can mimic for raw SQL under 2.0.
- The verifier runs ``tests/test_repository.py`` via ``pytest``;
  every test must pass.
