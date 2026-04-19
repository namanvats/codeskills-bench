# Task: Fix the daily-job scheduler's DST bug

The daily-job scheduler computes "the next 09:00 local time in
``Europe/London``" by adding a fixed UTC offset to now, rolling the
date forward, and converting back. Around the daylight-saving
transitions the job fires an hour early or an hour late — the fixed
offset ignores DST entirely.

Timezones that do not observe DST (for example ``Asia/Tokyo``) and
everyday non-transition dates currently work by coincidence. The
verifier tests include both DST-transition fixtures and non-DST
zones, and both must pass after your fix.

## Requirements

- Make the smallest reasonable code change.
- Do not modify anything under `tests/`.
- Do not pin or install any new dependencies.
- Preserve the public signature of ``next_9am_utc``.
- The fix must compute the next 09:00 local time using a
  DST-aware API. Do not hard-code offsets per zone.
- Non-DST zones (UTC, Asia/Tokyo) must keep working exactly as they
  do today.
- The scheduler must return a timezone-aware ``datetime`` in UTC.

## Notes

- The standard library ships a DST-aware timezone database via
  ``zoneinfo`` — it is already available in the environment.
- The verifier runs ``tests/test_scheduler.py`` via ``pytest``;
  every test must pass.
