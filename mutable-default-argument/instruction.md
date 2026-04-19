# Task: Fix shared-state leakage between subscriber groups

The notification subsystem exposes groups that callers can subscribe to
independently. In practice subscriptions are leaking: subscribers added
to one group end up visible from unrelated groups, and callers who pass
in their own list of pre-existing subscribers find that list silently
modified whenever the group is changed.

Your task is to locate the source of the leakage and fix it.

## Requirements

- Make the smallest reasonable code change.
- Do not modify anything under `tests/`.
- Do not change public class signatures unless strictly necessary.
- Preserve the behaviour of correctly-working code. In particular:
  - Callers that pass their own list of subscribers must retain
    ownership of that list; mutating a group must not mutate the
    caller's list.
  - A caller who deliberately passes an empty list must get an empty
    group — the empty list must not be treated as "no argument".
- Calling a method repeatedly with the same default argument must not
  accumulate state from previous calls.
- Classes whose design intentionally shares state across instances
  must continue to do so.

## Notes

- The package has several related modules. Only one of them is
  responsible for the leakage; the others handle adjacent concerns.
- The verifier runs `tests/test_subscribers.py` via `pytest`.
