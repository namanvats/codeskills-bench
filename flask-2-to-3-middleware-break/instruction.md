# Task: Fix the Flask 3.x upgrade fallout

The service's Flask install was upgraded from 2.x to 3.x. The
upgrade removed a decorator the app was using to run a one-time
initialization hook. Every test now fails because the app can no
longer even be constructed.

Your task is to restore the hook's behaviour using APIs that exist
in Flask 3.x, without changing the hook's observable effect.

## Requirements

- Make the smallest reasonable code change.
- Do not modify anything under `tests/`.
- Do not pin or install any new dependencies.
- The initialization callback must still fire **exactly once** across
  the lifetime of the app, on the first request the app handles.
- It must **not** fire more than once across many subsequent requests.
- It must **not** fire until a real request is served.
- Every other middleware registration must continue to work unchanged.
- Preserve the public signatures of ``create_app`` and ``register_hooks``.

## Notes

- Flask 3.x has equivalents for most of the v2.x lifecycle hooks.
  Consult the app's existing request hooks for patterns you can mimic.
- The verifier runs ``tests/test_app.py`` via ``pytest``; every test
  must pass.
