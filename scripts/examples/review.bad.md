# Review

## Goal
Exports should be better.

## Architecture
The worker talks to the storage service and the email service.

## Edge cases
- Big files.

## Decisions
1. Which queue to use?
3. Retention, 7 days or 30?
2. Whether to add an admin screen. Blocking: yes.

## Test plan
Run the unit tests and check it manually.

## Verdict
Verdict: maybe

Looks good overall, should be fine. TBD on the alarm owner.

## Scope gate
Reviewed the plan.
