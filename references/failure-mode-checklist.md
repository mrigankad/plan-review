# Failure mode and edge case checklist

Use these prompts when walking a plan. Skip a prompt only when the plan makes the case impossible and says why. Record a one-line answer for each prompt that applies.

## By component type

### Web or API endpoint
- Request with an empty body, a missing field, a wrong type, and a value at the limit.
- Timeout on the caller side: what does a retry do? Is the operation idempotent?
- Authorization: can user A read or change user B's object by changing one id?
- Response size: what happens at 10 times the expected size? Is there a cap?
- Error shape: does a 5xx leak an internal message or a stack trace?

### Queue or job worker
- Worker crash after the side effect and before the acknowledgement. Is the side effect repeated?
- Poison message: a message that fails every time. Is there a dead-letter queue and an alarm?
- Ordering: does the plan assume order that the queue does not guarantee?
- Lease or visibility timeout shorter than the longest job.
- Backlog: how many messages can queue before a customer notices, and what is the alarm threshold?

### Database
- Migration on a table with 10 million rows: lock time, backfill time, and whether it can run online.
- Unique constraint added to a column with existing duplicates. Who cleans them up?
- Read replica lag: does the new read path need the write it just made?
- Transaction scope: does a partial failure leave some rows written?
- Index added or dropped: which queries get slower while it builds?

### External service or API
- Rate limit: what is the limit, and what does the plan do at 80 percent of it?
- Timeout and retry count, with backoff. Is there a circuit breaker?
- Changed response format: how is the adapter tested against the real format?
- Outage: does the plan fail open, fail closed, or queue? Which one, and who decided?
- Credentials: where are they stored, when do they expire, and who rotates them?

### Cache
- Cold start: what is the load on the origin when the cache is empty?
- Stale data: how long can a user see old data, and is that acceptable in writing?
- Key collision between tenants or between versions of the schema.
- Invalidation: which writes invalidate which keys? Is any write missing from the list?

### Frontend or client
- Slow network and offline behaviour: what does the user see?
- Double submit: is the action idempotent or is there a disabled state?
- Old client against new server: which version is supported, for how long?
- Accessibility failure: keyboard only, screen reader, zoomed to 200 percent.

### Scheduled job
- Two runs overlap: is there a lock or a check for a run in progress?
- Clock: which time zone, and what happens at a daylight saving change?
- Missed run: does the next run catch up, and is the catch-up bounded?

## By input

| Input | Ask |
|---|---|
| Empty | What is returned, and is it distinguishable from an error? |
| One item | Does a loop or a pagination edge break at one? |
| At the limit | Is the limit inclusive? Is the behaviour the same either side? |
| Duplicate | Is it rejected, merged or counted twice? |
| Very large | What is the time and memory at 10 times the expected size? |
| Unicode and locale | Are lengths counted in bytes or characters? Are sorts locale aware? |
| Time | What time zone, and what happens across a day boundary or a DST change? |
| Concurrent | Which two requests can race, and what does the second one see? |

## Test coverage check
For each failure mode or edge case that matters, write one test line:

`T<n>: <path>, <input>, expected <observable result>`

A failure mode with no test line is either accepted risk (write it as a decision) or a gap (write a test).

## Numbers to ask for
- Expected rows, requests or events per day, and at the peak hour.
- Latency targets at p95 or p99, in milliseconds, with the window they are measured over.
- Cost per 1,000 operations, if the plan adds a managed service.
- Recovery time objective and recovery point objective, in minutes.
