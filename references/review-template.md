# Plan review template

Copy this skeleton into `review.md`. The linter matches sections by keyword in their headings, so keep the words in the headings. Every section below is required.

```
# Plan review: <plan name>

## Scope gate
<plan name, date or version, author goal, the input type, and the decision to proceed>

## Goal restatement
<two or three sentences in your own words, then any gap from the author goal>

## Architecture and data flow
<one arrow line per flow, then one line per boundary with its contract>

## Edge cases
- <input>: <expected behaviour>

## Failure modes
- <component or boundary>: <what fails>; detected by <how>; left behind <state>; seen by <who>

## Test plan
- T1: <what to do, on which path or environment>. Expected: <observable result>.

## Migration and rollback
<schema or config steps, the rollback action, its time, the owner, and whether it was drilled>

## Decisions
1. <question>. Options: <a>, <b>. Recommendation: <choice>. Reason: <why>. Blocking: yes|no.

## Verdict
Verdict: approve | approve with changes | rework

<changes needed to reach the next verdict, one per line>
```

## Section notes

### Scope gate
This section decides whether the review should happen at all. If the input is code, say so and route it to the change-review skill. If the input has no goal, the verdict will be rework; still complete the review.

### Goal restatement
The test is whether a stranger could build the right thing from your sentences. Name the user, the outcome and the thing it replaces. Two to four sentences is typical; under 20 words is a sign the goal was copied rather than understood.

### Architecture and data flow
Use `->` for each step. Mark each boundary with the contract: schema, timeout, retry count, auth, ordering. A component with no arrow in or out is either unused or unexplained.

### Edge cases
List inputs, not features. Good prompts: empty, exactly at a limit, one more than a limit, duplicates, concurrent requests, retries, unicode, time zones, the first run on existing data.

### Failure modes
Each item answers four questions: what fails, how it is detected, what state is left, and who notices. A failure with no detection is a silent failure, and that is a finding.

### Test plan
Each test names a path (staging, a command, a fixture), an input and an expected result. A test plan that says "unit tests and manual QA" has no expected results and is a WARN.

### Migration and rollback
A rollback needs an action, an owner and a time. "Revert the commit" is not a rollback for a change that already wrote to a table. If rollback is impossible, say so and make it a blocking decision.

### Decisions
Numbered from 1 with no gaps. Each decision has two or more options, one recommendation, a reason, and a blocking flag. A blocking decision is one where the build cannot start until someone answers it.

### Verdict
Use only the three allowed values, exactly. `approve` requires that no decision is blocking. `approve with changes` lists the changes in the same section. `rework` means the plan needs a different shape, not a few edits.
