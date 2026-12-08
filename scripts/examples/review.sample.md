# Plan review: async CSV export for large order sets

## Scope gate
Input is a design plan, 4 pages, dated 2026-11-30, titled "Async export". Author goal as stated in section 1: customers who request more than 50,000 rows get an emailed download link within 10 minutes, and the web request returns in under 1 second. Reviewed against that goal. Proceeding with the review.

## Goal restatement
After this work, a customer who asks for an export above 50,000 rows gets a job id at once and an email with a download link when the file is ready. The synchronous download stays for smaller exports. The change replaces the long web request for large files and nothing else in the order flow.

## Architecture and data flow
Data flow as the plan describes it:

`web -> enqueue(job v1) -> queue -> worker -> object store -> email service -> customer`

Boundaries:
- web to queue: job schema v1, enqueue returns in under 50 ms or the request fails with 503.
- worker to object store: PUT of CSV up to 2 GB, three retries with backoff, idempotent by job id.
- object store to email: presigned URL valid for 24 hours, sent once per job.

## Edge cases
- Zero rows: the worker must write a CSV with the header only, and send the email as normal.
- Exactly 50,000 rows: stays on the synchronous path, as the boundary is inclusive there.
- Two identical export requests inside one minute: deduplicated on the filter hash, one job returned twice.
- First run against an order table with rows lacking a currency code: the export writes the row with an empty currency field and logs the order id.

## Failure modes
- Worker crashes after upload, before the email: job stays running until the 15-minute lease expires, then retries. The object is overwritten by key, so no orphan is left. Customer sees the email late, not never.
- Queue unavailable at enqueue: the web request returns 503 and writes nothing. The client retries; the job id is only issued after the enqueue succeeds.
- Email service rejects the send: the job is marked `email_failed` and an alarm fires after 3 failures in 1 hour. The download link remains valid for 24 hours and can be resent from the admin tool.

## Test plan
- T1: kill the worker after upload, on staging using the chaos script. Expected: exactly one email and one object under the job key.
- T2: export with zero matching rows. Expected: CSV with header only, status `done`, one email.
- T3: enqueue with the queue stopped. Expected: HTTP 503, no job row written.
- T4: rollback drill, flag `EXPORT_ASYNC=false` on staging. Expected: new requests take the synchronous path within 60 seconds, queued jobs finish.

## Migration and rollback
No schema change to existing tables; one new table `export_jobs` is additive. Rollback: set `EXPORT_ASYNC=false` and redeploy (about 1 minute). Jobs already queued finish. The new table is left in place and ignored. Owner: platform on-call. Drill T4 was run on staging on 2026-12-01 and took 48 seconds.

## Decisions
1. Queue versus scheduled job. Options: a queue (reacts in seconds, one more managed service), or a cron job every 5 minutes (no new service, up to 5 minutes late). Recommendation: cron for phase 1, move to the queue in phase 2 if the lateness matters to customers. Reason: the team already runs cron jobs and the 10-minute target has room for it. Blocking: no.
2. Retention of the file. Options: 24 hours, 7 days, 30 days. Recommendation: 7 days, which matches the order history window in the support tool. Reason: support asks for re-sends after a week. Blocking: yes, because the bucket lifecycle rule cannot be set until this is answered.
3. Admin screen for failed jobs. Options: include in this plan, or a follow-up plan. Recommendation: follow-up plan; the alarm and the admin resend tool cover phase 1. Reason: keeps the first release to the goal. Blocking: no.

## Verdict
Verdict: approve with changes

Changes needed to reach approve:
- Answer decision 2 (file retention) and write the lifecycle rule into the plan.
- Name the owner of the email service failure alarm in the failure modes section.
