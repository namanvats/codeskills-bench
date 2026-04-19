# Task: Fix the lost-update race in the shared counter

The shared counter is leaking increments under concurrent callers. A
stress test that spins 10 threads each incrementing the counter 50
times reliably ends up with a final value below the expected 500 —
updates are being lost between the read and write of the
``increment`` method.

Your task is to make the counter's mutating operations atomic with
respect to concurrent callers.

## Requirements

- Make the smallest reasonable code change.
- Do not modify anything under `tests/`.
- Do not remove the ``time.sleep`` call in the middle of the
  increment. It is there intentionally to expose the race and
  simulate a slow critical section.
- Preserve the public signatures of ``Counter.__init__``,
  ``Counter.increment``, ``Counter.decrement``, ``Counter.bulk_add``,
  and ``Counter.value``.
- Increments and decrements must both be atomic. Two threads
  incrementing simultaneously must not lose updates, and a thread
  incrementing while another is decrementing must not deadlock.
- Do not wrap the entire module in a single global lock — the fix
  should scope the locking to the counter instance.
- Reads (``value``) must remain correct under concurrent writes.

## Notes

- The standard library's ``threading`` module has every primitive you
  need for this fix.
- The verifier runs ``tests/test_counter.py`` via ``pytest``; every
  test must pass.
