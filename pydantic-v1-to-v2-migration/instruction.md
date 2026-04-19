# Task: Finish a stalled Pydantic v1 → v2 migration

The configuration layer was halfway migrated from Pydantic v1 to
Pydantic v2 and the migration stalled. The application no longer
imports — ``pytest`` fails at collection time because the package
still uses at least one API that v2 removed.

Your task is to finish the migration so the application imports,
loads settings from environment variables, and validates user-supplied
models correctly under Pydantic v2.

## Requirements

- Make the smallest reasonable code change.
- Do not modify anything under `tests/`.
- Do not pin or install any new dependencies; work with the versions
  already installed in the environment.
- Preserve public class names, field names, and method names.
- Defaults, environment-variable prefixes, and validator logic must
  behave the same as they did in the v1 code — same settings, same
  coercions, same error messages.
- Do not change unrelated modules "while you are there".

## Notes

- Pydantic v2 moved some v1 imports into a companion package that is
  already installed in the environment.
- The verifier runs ``tests/test_config.py`` via ``pytest``; every
  test must pass.
