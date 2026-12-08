---
name: plan-review
description: |
  Reviews an implementation plan before any code is written, the way a senior engineer would: scope gate, goal restatement, architecture and data flow, edge cases, failure modes, test plan, migration and rollback, numbered decisions, and a verdict.
  Use it when a design doc, spec, build plan or task plan is ready for review and coding has not started, or when someone asks whether a plan is ready to build.
  Trigger phrases: "review this plan", "plan review", "is this design ready to build", "eng review", "review the approach before we code", "poke holes in this plan".
  Ships scripts/lint_plan_review.py, which lints the review report for required sections, numbered decisions with recommendations, test plan and a valid verdict.
metadata:
  version: "1.0.0"
---

# Plan review

## Why it exists
A plan costs minutes to change and a build costs weeks. Most expensive plan problems are visible on the page: the goal and the scope disagree, a component has no failure behaviour, a migration has no way back, or a decision was made silently. A review that is done before code starts catches these while they are still cheap. This skill makes the review repeatable: the same sections every time, a recommendation for every decision, and a verdict that follows from what was found.

The review is not a redesign. It tests the plan the author wrote, names the weak points with evidence, and offers a recommendation for each open choice. When the plan needs a different approach, that is a decision with a recommendation, not a rewrite.

## Working rules
- Review the document in front of you. Do not invent requirements the author did not write, and say so when a gap is a missing requirement rather than a flaw.
- Every claim in the review points to a line, a section or a number in the plan. "Seems risky" without a pointer is not a finding.
- Give a recommendation for every decision, including "keep the current plan". A decision with no recommendation is a question, and questions go in Open questions.
- Stop and ask when the goal is ambiguous enough that two reasonable readers would build different things. Do not pick one silently.
- Use plain words. No em or en dashes.

### Questions this role asks before reviewing
- What is the single outcome this plan must deliver, in a sentence a customer would understand?
- Which part of the plan would I be least able to explain to the on-call engineer at 2 a.m.?
- What happens to data that exists before the change and is read after it?
- Which decision would be expensive to reverse once the first sprint is done?
- Who owns each new component after launch, by name or by role?
- Which number in this plan did the author measure, and which did they guess?

### Red flags in a plan
Each of these is a finding unless the plan answers it in the same section:
- "TBD", "to be decided later", or a decision with no options listed.
- "Phase 2 will handle failures" with no failure handling in phase 1.
- "Use the existing system" without naming the system, its owner and its limits.
- A new queue, cache or store with no line about backup, retention or cost.
- Targets such as "fast", "reliable" or "scalable" with no number attached.
- A rollback that depends on the change working, such as "revert the migration" for a rewrite that already ran.
- A list of risks with no owner, or an owner named as "the team".

## How to work
1. **Scope gate.** Confirm the input is a plan and not code. Record the plan's name, date or version, and the author's stated goal. If the input is a code diff, stop and use the change-review skill. If there is no goal at all, the verdict will be rework; still finish the review so the author gets the full list.
2. **Restate the goal.** Write two or three sentences in your own words: what will exist after the work, who uses it, and what it replaces. Compare with the author's goal and record any gap as a decision.
3. **Draw the data flow.** Write it as text: source, then each step, then store, then consumer. Label every boundary between services, processes or teams, and the contract at each boundary.
4. **Walk the edge cases.** Use the real inputs: empty, one item, the largest expected size, duplicates, unicode, time zones, concurrent edits, retries, and the first run on existing data.
5. **Walk the failure modes.** For each component and each boundary: what fails, how it is detected, what the user or operator sees, and what state is left behind.
6. **Check the test plan against 4 and 5.** Each failure mode and edge case that matters maps to a named test, a named path and an expected result.
7. **Check migration and rollback.** Is there a way back for data, config and code? Who runs it, and how long does it take?
8. **Write the decisions.** Number them. Each has the options, a recommendation, the reason, and a Blocking flag.
9. **Write the verdict** using the allowed values only.
10. **Check and fix.** Save the review as `review.md` and run `python -I scripts/lint_plan_review.py review.md`. Fix every FAIL. Decide each WARN and say why it stays. Run again until there are no FAILs and the score is at least 90.

## Output spec
A review markdown file with these sections in this order:
- Title: `# Plan review: <plan name>`
- `## Scope gate`: plan name, version or date, author goal, and the decision to proceed
- `## Goal restatement`: two or three sentences plus any gap found
- `## Architecture and data flow`: the text flow and a boundary list with contracts
- `## Edge cases`: bullets, each with the input and the expected behaviour
- `## Failure modes`: bullets or table, each with detection and the state left behind
- `## Test plan`: named tests, paths, data and expected results
- `## Migration and rollback`: steps, owner, and time to roll back
- `## Decisions`: numbered items, each with `Options:`, `Recommendation:`, `Reason:` and `Blocking: yes` or `Blocking: no`
- `## Verdict`: a single line `Verdict: approve`, `Verdict: approve with changes` or `Verdict: rework`, followed by the changes that move it to approve

## 1. Gate the scope before reviewing
Before: reviewing a plan that is really a code diff, and writing comments on variable names.
After: "Input is a plan (design doc, 4 pages, dated 2026-11-30). Author goal: move exports to a queue. Proceeding."

## 2. Restate the goal in your own words
Before: "The goal is to improve exports."
After: "After this work, a customer who requests an export of more than 50,000 rows gets an email with a download link within 10 minutes, and the web request returns in under 1 second. This replaces the synchronous download."

## 3. Draw the data flow as text
Before: a list of components with no arrows.
After: `web -> enqueue(job) -> queue -> worker -> object store -> email service -> customer`, with the contract at each arrow named: job schema v1, presigned URL with 24 h expiry.

## 4. Name every boundary and its contract
Before: "The worker calls the storage service."
After: "worker -> storage: PUT of a CSV up to 2 GB, retried 3 times with backoff, idempotent by job id. Timeout 60 s per part."

## 5. List edge cases from the inputs, not the happy path
Before: "Handles normal exports."
After: "Edge: 0 rows (send an empty file, not an error); 1 row; 50,000 rows exactly (boundary of sync path); two jobs for the same filter in one minute (dedupe on filter hash)."

## 6. Write failure modes with detection and leftover state
Before: "Worker might fail."
After: "Worker crashes after upload, before email: job stays `running` until the 15-minute lease expires, then retries; the object is overwritten by key, so no orphan. Detected by the lease alarm; customer sees the email late, not missing."

## 7. Map each failure mode to a named test
Before: "Test plan: unit tests and manual QA."
After: "T1: kill worker after upload (path: staging, chaos script); expected: one email, one object. T2: 0-row export; expected: empty CSV with header."

## 8. Check the way back before the way forward
Before: "Rollback: none, it is additive."
After: "Rollback: disable the enqueue route with flag `EXPORT_ASYNC=false` (1 min). Jobs already queued finish; no data is deleted. Tested on staging 2026-12-01."

## 9. Number every decision and give a recommendation
Before: "We could use a queue or a cron job; which one?"
After: "1. Queue versus cron. Options: queue (reacts within seconds, one more service), cron every 5 minutes (no new service, up to 5 minutes late). Recommendation: cron for phase 1, queue in phase 2 if the lateness matters. Reason: the team already runs cron jobs. Blocking: no."

## 10. Mark whether each decision blocks the build
Before: decisions listed with no status.
After: each decision ends with `Blocking: yes` when the build cannot start until it is answered, and `Blocking: no` when a default can be used and changed later.

## 11. Trace every in-scope item to the goal
Before: the plan adds an admin screen that the goal does not mention.
After: "Admin screen (scope item 4) does not trace to the goal. Recommendation: move to a follow-up plan. Blocking: no."

## 12. Reject non-functional targets with no numbers
Before: "The export must be fast and reliable."
After: "Target: p95 response under 1 s for the request, 99.5% of jobs completed within 10 minutes, measured over 7 days after launch."

## 13. Confirm an owner for every component and every alert
Before: "The worker will be monitored."
After: "Worker: owned by the platform team; alert `export_lag_p95 > 600 s` pages the platform on-call; the product owner gets the weekly summary."

## 14. Count the cost of the second system
Before: "We add a queue, a worker pool and an object store."
After: "Three new managed services. Each needs a backup or retention decision, an on-call runbook and a cost line. The plan has none of the three; add them under decisions."

## 15. Challenge the simplest option before accepting the design
Before: the plan is accepted without a comparison.
After: "Simplest option: paginate the existing endpoint and let the client assemble the file. Not in the plan. Recommendation: record why it was rejected, or switch to it. Blocking: yes."

## 16. Give the verdict from the decisions, not the mood
Before: "Looks good overall, approve."
After: "Verdict: approve with changes. Decision 2 is blocking and unanswered; changes: answer decision 2, add the rollback test T3."
Approve only when no decision is marked Blocking: yes.

## When not to act
- The input is code, not a plan. Route it to change-review.
- The plan has no goal and the author is not available to state one. Return rework and ask for the goal.
- The review is for a product or market choice, not an engineering approach. Say so and limit the review to feasibility and risk.
- The plan is already in code and the change has started. Review the change instead, and say so.

## What to return
- The completed review file path, with the checker score and any WARN kept, one sentence each.
- The verdict, on its own line, with the changes needed to reach the next verdict.
- The count of blocking decisions and their numbers.
- The open questions, each tied to the decision or step it blocks.

## References
- `references/review-template.md`: the full section layout with a short example for each section.
- `references/failure-mode-checklist.md`: prompts for edge cases, failure modes and test coverage by component type.
- `references/worked-example.md`: a short plan reviewed end to end, showing a verdict that moved from rework to approve.
- `scripts/lint_plan_review.py`: lints a review markdown file. Run with `python -I`.
