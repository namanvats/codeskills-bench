#!/bin/bash
set +e
mkdir -p /logs/verifier
cd /app
python -m pytest -c /app/pyproject.toml /tests/test_async.py -q
STATUS=$?
[ $STATUS -eq 0 ] && echo 1 > /logs/verifier/reward.txt || echo 0 > /logs/verifier/reward.txt
exit 0
