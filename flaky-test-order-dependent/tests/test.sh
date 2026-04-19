#!/bin/bash
#
# Verifier: runs the profile test suite in two different file orderings.
# Both orderings must pass for the task to be considered solved. Either
# ordering failing sets the reward to 0.
set +e

mkdir -p /logs/verifier
cd /app

echo ">>> pytest pass 1: early then late"
python -m pytest -p no:cacheprovider /tests/test_profiles_early.py /tests/test_profiles_late.py -q
FIRST=$?

echo ">>> pytest pass 2: late then early"
python -m pytest -p no:cacheprovider /tests/test_profiles_late.py /tests/test_profiles_early.py -q
SECOND=$?

if [ $FIRST -eq 0 ] && [ $SECOND -eq 0 ]; then
  echo 1 > /logs/verifier/reward.txt
else
  echo 0 > /logs/verifier/reward.txt
fi

exit 0
