# Task: Break a circular import that prevents the app from loading

Importing the package fails with an ``ImportError``:

```
ImportError: cannot import name 'HEADER' from partially initialized
module 'app.formatter' (most likely due to a circular import)
```

The error comes from a pair of modules that import from each other at
the top of the file. Your task is to restructure the code so the
import graph has no cycles.

## Requirements

- Make the smallest reasonable code change.
- Do not modify anything under `tests/`.
- Do not change the public API surface of ``app.formatter`` or
  ``app.greeter`` — callers that import ``greet``, ``combine``, or
  ``HEADER`` from those modules must keep working.
- The fix must survive a fresh process: ``python -c "from app.main
  import run"`` must succeed without first importing anything else.
- Do not work around the cycle with a runtime import inside a hot
  path — callers read ``HEADER`` frequently and should not pay for
  a function call every time.

## Notes

- Extract the shared value to a new or existing neutral module if
  that makes the cycle go away.
- The verifier runs ``tests/test_import.py`` via ``pytest``; every
  test must pass.
