# Task: Fix config precedence

The application resolves its runtime settings from three sources: built-in
defaults, environment variables (`APP_*`), and a user-supplied config dict.

The intended precedence is:

    user config  >  environment  >  defaults

At least one source is not being applied correctly — for some combinations
of env vars and user config, the final settings come out wrong.

Your task is to make the implementation respect the intended precedence
for every combination of sources.

## Requirements

- Make the smallest reasonable code change.
- Do not modify anything under `tests/`.
- Do not hardcode values just to pass tests.
- Preserve the public API of every module: function names, signatures,
  and documented behaviour must stay the same for callers that are not
  part of the bug.
- The fix must work for every entry point into the settings layer, not
  just one call path.
- Repeated calls must not mutate any module-level state.

## Notes

- The project has several configuration-related modules. Only one of them
  is responsible for the precedence rule; the others handle adjacent
  concerns (name normalization, type validation, file loading, error
  types). Read before editing.
- The verifier runs `tests/test_app.py` via `pytest`. All tests must pass.
