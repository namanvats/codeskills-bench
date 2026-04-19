# Task: Make the /users endpoint accept both old and new payload shapes

The user-endpoint payload was migrated last quarter from the old shape:

```json
{"id": 42, "name": "alice"}
```

to the new shape:

```json
{"uid": "u-42", "display_name": "alice"}
```

The cutover assumed every client would migrate on schedule. Several
have not. Until they do, the endpoint must accept and respond to
both shapes correctly, so that neither set of clients breaks.

Currently the endpoint only speaks the new shape. Old-client traffic
is receiving validation errors.

## Requirements

- The endpoint must accept the old request shape (with ``id`` and
  ``name``) and respond with a matching old-shape body that includes
  the user's ``role``.
- The endpoint must continue to accept the new request shape (with
  ``uid`` and ``display_name``) and respond with a matching new-shape
  body.
- The response shape must match the request shape every time — do not
  return a mixture.
- Do not modify anything under ``tests/``.
- Do not weaken existing validation. Requests that mix both shapes
  (for example ``{"id": 1, "uid": "u-1"}``) must still be rejected.
  Requests that match neither shape must still be rejected.
- Calling the handler multiple times with the same request payload
  must return the same response.
- Do not fork the internal user representation — the stored user
  object must be the same regardless of which shape the caller used.
- Make the smallest reasonable code change.

## Notes

- The repository contains several request-handling modules. Only a
  subset of them are on the code path that touches the payload shape.
- The verifier runs ``tests/test_api.py`` via ``pytest``; every test
  must pass.
