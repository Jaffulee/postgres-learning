# 05 - Deliver with a transactional outbox

[Previous](../04-concurrency/README.md) | [Index](../INDEX.md) | [Next](../06-scale/README.md)

Prerequisite: module 03. Read [guarantees](../../docs/architecture.md) and the
[worker](../../src/live_lab/worker.py). Predict the effect of worker death after
the receiver commits but before the worker acknowledges.

Run receiver + two workers in separate terminals, then push 100 unique events.
Run diagnostics and inspect `SELECT count(*) FROM course.receipts;` in psql.
New receipts should equal newly delivered events; prior labs may contribute backlog.
Multiple workers use `FOR UPDATE SKIP LOCKED`, not a race-prone SELECT then UPDATE.
HTTP occurs after lease commit. Completion includes the UUID lease token.

Break: stop receiver, restart as `live-lab serve receiver --fault 500`. Push one
event, watch worker output and run diagnostics. Expect HTTP 500, increasing attempts,
backoff, then `dead` after five failures. Restart receiver with `--fault timeout`
to explore ambiguous completion: it sleeps six seconds while the worker waits five.
Restore normal receiver and use the [reviewed replay procedure](../../docs/runbook.md).

Crash exercise in a scratch database: configure ingest, receiver, example and worker
terminals with the same scratch `DATABASE_URL` (restart services after changing it).
Stop both workers, leave the normal receiver
running and push one event. Run `python examples/crash_after_send.py`; the
[example](../../examples/crash_after_send.py) commits the lease and sends its
envelope but deliberately omits `finish`. Record the printed event/outbox IDs.
In psql inspect the rows, substituting those IDs:

```sql
SELECT status,attempts,lease_until FROM course.outbox WHERE id=YOUR_OUTBOX_ID;
SELECT delivery_key FROM course.receipts WHERE delivery_key='event-YOUR_EVENT_ID';
```

Expect a pending leased row and one receipt. After 30 seconds restart one worker;
the same row becomes delivered with another attempt and still one receipt.
This demonstrates the database state left by a crash after the send.
Use [integration tests](../../tests/test_pipeline.py) for stale token fencing.

Ordering exercise: delay one entity event and let a higher version arrive first.
The receipt demo stores both. Design a receiver projection that ignores stale
versions while still retaining an audit trail. Transport retries do not impose order.

Optional worked solution: `python examples/receiver_projection.py` uses separate
`receiver_audit` and `receiver_state` tables. Predict what remains after version 2,
version 1, an identical replay and a conflicting replay arrive in that order.
Expect `conflicting replay rejected`, then `audit rows: 2; current version: 2`.
The [example](../../examples/receiver_projection.py) commits the audit receipt and
projection together and uses `(source,event_key)` as the original event identity.
Equal versions with different keys retain the first projection, matching the
baseline policy. It demonstrates the SQL boundary; the HTTP receiver is unchanged.
Break: remove the version guard in the example, rerun and explain the failed
assertion. Fix by restoring it. Each run uses a new synthetic entity.

Complete when you can explain at-least-once effects, lease expiry, retry exhaustion,
idempotent receivers and safe replay. Read [SELECT locking](https://www.postgresql.org/docs/18/sql-select.html).
