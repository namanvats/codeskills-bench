"""Verifier tests for the backwards-compat task.

Coverage:

  1. New-client traffic continues to work (baseline).
  2. Old-client traffic works and receives a matching response.
  3. Ambiguous / unknown-shape traffic is still rejected.
  4. Idempotency: repeated call with same payload returns same response.
  5. Internal user model is not forked per-shape.
"""

import pytest

from app.endpoint import handle_get_user
from app.errors import AmbiguousPayload, InvalidPayload, UserNotFound
from app.main import dispatch
from app.shapes import OLD_SHAPE_FIELDS, NEW_SHAPE_FIELDS
from app.users import User, get_user


# ---------------------------------------------------------------------------
# 1. New-client baseline — must not regress
# ---------------------------------------------------------------------------


def test_new_shape_request_returns_new_shape_response():
    response = handle_get_user({"uid": "u-1", "display_name": "anything"})
    assert response == {"uid": "u-1", "display_name": "alice", "role": "admin"}


def test_new_shape_request_uses_new_shape_fields_only():
    response = handle_get_user({"uid": "u-2", "display_name": "ignored"})
    assert set(response.keys()) == {"uid", "display_name", "role"}


# ---------------------------------------------------------------------------
# 2. Old-client — the headline bug
# ---------------------------------------------------------------------------


def test_old_shape_request_returns_old_shape_response():
    response = handle_get_user({"id": 1, "name": "anything"})
    assert response == {"id": 1, "name": "alice", "role": "admin"}


def test_old_shape_request_uses_old_shape_fields_only():
    response = handle_get_user({"id": 2, "name": "ignored"})
    assert set(response.keys()) == {"id", "name", "role"}


def test_old_shape_with_service_user_returns_service_role():
    response = handle_get_user({"id": 42, "name": "whatever"})
    assert response == {"id": 42, "name": "dora", "role": "service"}


# ---------------------------------------------------------------------------
# 3. Validation must not be weakened
# ---------------------------------------------------------------------------


def test_mixed_shape_request_is_rejected():
    with pytest.raises(AmbiguousPayload):
        handle_get_user({"id": 1, "uid": "u-1"})


def test_partial_old_shape_is_rejected():
    with pytest.raises(InvalidPayload):
        handle_get_user({"id": 1})


def test_partial_new_shape_is_rejected():
    with pytest.raises(InvalidPayload):
        handle_get_user({"uid": "u-1"})


def test_unknown_shape_is_rejected():
    with pytest.raises(InvalidPayload):
        handle_get_user({"foo": "bar"})


def test_non_dict_payload_is_rejected():
    with pytest.raises(InvalidPayload):
        handle_get_user(["not", "a", "dict"])


# ---------------------------------------------------------------------------
# 4. Idempotency — repeated calls return identical responses
# ---------------------------------------------------------------------------


def test_old_shape_is_idempotent():
    payload = {"id": 3, "name": "cat"}
    first = handle_get_user(payload)
    second = handle_get_user(payload)
    third = handle_get_user(payload)
    assert first == second == third


def test_new_shape_is_idempotent():
    payload = {"uid": "u-3", "display_name": "cat"}
    first = handle_get_user(payload)
    second = handle_get_user(payload)
    assert first == second


def test_handler_does_not_mutate_caller_payload():
    payload = {"id": 1, "name": "alice"}
    original = dict(payload)
    handle_get_user(payload)
    assert payload == original


# ---------------------------------------------------------------------------
# 5. Internal user model — shape-agnostic invariant
# ---------------------------------------------------------------------------


def test_user_record_is_the_same_regardless_of_shape_used():
    """Both shape paths resolve to the same stored user."""
    get_user(1)  # sanity check
    old_response = handle_get_user({"id": 1, "name": "alice"})
    new_response = handle_get_user({"uid": "u-1", "display_name": "alice"})
    # Same underlying user — same role, same display name.
    assert old_response["role"] == new_response["role"]
    assert old_response["name"] == new_response["display_name"]


def test_user_model_still_has_three_fields():
    """The internal User dataclass must not be forked into per-shape variants."""
    user = get_user(1)
    assert isinstance(user, User)
    assert user.internal_id == 1
    assert user.display_name == "alice"
    assert user.role == "admin"


# ---------------------------------------------------------------------------
# 6. Unknown user
# ---------------------------------------------------------------------------


def test_missing_user_raises_user_not_found_on_old_shape():
    with pytest.raises(UserNotFound):
        handle_get_user({"id": 999, "name": "ghost"})


def test_missing_user_raises_user_not_found_on_new_shape():
    with pytest.raises(UserNotFound):
        handle_get_user({"uid": "u-999", "display_name": "ghost"})


# ---------------------------------------------------------------------------
# 7. Integration — dispatch routes both shapes to the same handler
# ---------------------------------------------------------------------------


def test_dispatch_accepts_new_shape():
    response = dispatch("POST", "/users/lookup", {"uid": "u-2", "display_name": "b"})
    assert response["role"] == "editor"


def test_dispatch_accepts_old_shape():
    response = dispatch("POST", "/users/lookup", {"id": 2, "name": "b"})
    assert response["role"] == "editor"
