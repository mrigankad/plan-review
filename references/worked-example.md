# Worked example: a plan that moved from rework to approve

The plan under review is an invented "shared notification preferences" change. Users choose which emails they receive; the plan adds a table, an API and a nightly sync to the mail provider.

## Pass 1: scope gate and goal
Input: a plan, one page, no date. The author goal is absent; the title says "notification preferences" only.

Review decision: no goal, so the verdict cannot be better than rework. The review continues so the author receives the whole list.

Goal restatement written by the reviewer: "After this change, a user can turn off marketing email from the account page, and the mail provider stops sending marketing email to that user within 24 hours." Gap recorded: the author did not say whether transactional email is affected.

Decision 1 (blocking): does the preference apply to transactional email (receipts, password resets)? Options: all mail, marketing only. Recommendation: marketing only, because a password reset must always arrive. Reason: legal and support both depend on it. Blocking: yes.

## Pass 2: data flow and boundaries
The plan says "preferences are synced to the mail provider nightly". The reviewer wrote the flow:

`account page -> preferences API -> preferences table -> nightly sync -> mail provider`

Boundary found missing: a user who opts out at 09:00 still receives mail sent by a batch that ran at 08:00. The plan has no rule for this. Recommendation: check the preference at send time, not only at sync time. Blocking: no.

## Pass 3: failure modes and test plan
Failure mode: the nightly sync fails halfway. The plan says "retry". The reviewer asked: what state is left? Answer missing from the plan: some users synced, some not, and no record of which. Decision 2 (blocking): make the sync idempotent by sending the full preference state each run, not a diff.

Test plan: "run tests". Reviewer requested named tests. Author added:
- T1: opt out in the UI, run the sync, confirm the provider shows the opt-out. Expected: opt-out present within one run.
- T2: sync killed after 50 percent. Expected: rerun completes, all users match, no duplicate subscriptions.

## Pass 4: migration and rollback
The plan had no rollback. Reviewer asked for one. Author wrote: "Rollback: stop the nightly job and restore the previous send path; preference table kept." Reviewer checked that the previous send path still exists in the codebase. It did, behind a flag.

## Pass 5: verdict
Verdict on the first pass: rework, because the goal was missing and two blocking decisions were open.

After the author answered decisions 1 and 2 and added T1, T2 and the rollback, the second review gave:

Verdict: approve with changes

Changes needed to reach approve:
- Write the decision on send-time checks into the plan (decision 3, now answered).
- Name the owner of the sync job alarm.

Blocking decisions at the time of the second review: none. The verdict is "approve with changes" and not "approve" because the alarm owner is a named change, not a question.

## What the example shows
- A missing goal forces rework even when the rest of the plan is careful.
- Blocking decisions stay visible until they are answered in the plan itself, not in a chat.
- The second verdict is earned by pointing to the text that changed.
