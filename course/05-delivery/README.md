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

Crash exercise in a scratch database: call `claim(conn)` from a Python shell, send
its envelope with the same delivery key, then exit without calling `finish`.
After 30 seconds a worker reclaims it. Expect one receipt despite repeated HTTP.
Use [integration tests](../../tests/test_pipeline.py) for stale token fencing.

Ordering exercise: delay one entity event and let a higher version arrive first.
The receipt demo stores both. Design a receiver projection that ignores stale
versions while still retaining an audit trail. Transport retries do not impose order.

Complete when you can explain at-least-once effects, lease expiry, retry exhaustion,
idempotent receivers and safe replay. Read [SELECT locking](https://www.postgresql.org/docs/18/sql-select.html).
