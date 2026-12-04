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
event, watch worker output and run diagnostics. Record the printed `outbox_id` for
replay. Expect HTTP 500, increasing attempts, backoff, then `dead` after five
failures. Restore the normal receiver and use the
[reviewed replay procedure](../../docs/runbook.md) for the identified dead row.

Optional timeout extension: restart receiver with `--fault timeout` and push one
event to explore ambiguous completion. It sleeps six seconds while the worker waits
five. Restore the normal receiver afterwards and observe retry/deduplication.

## Optional: prepare an isolated crash drill

Stop existing ingest/receiver/worker processes with Ctrl+C first. From an activated
shell at repository root, create a separate database once:

```powershell
docker compose exec postgres createdb -U learner live_lab_scratch
$env:DATABASE_URL='postgresql://learner:learner@127.0.0.1:5432/live_lab_scratch'
live-lab init
```

In Bash the environment line is:

```bash
export DATABASE_URL='postgresql://learner:learner@127.0.0.1:5432/live_lab_scratch'
```

If `createdb` reports that the database already exists, preserve it and use it;
do not drop it to repeat the exercise. Use your configured host port if different.
Repeat the environment-variable assignment in **every** service/command terminal
after activating its environment. Start ingest and the normal receiver; leave the
workers stopped. Inspect this database with
`docker compose exec postgres psql -U learner -d live_lab_scratch`.

Crash exercise: configure ingest, receiver, example and worker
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

When finished, stop those services and restore configuration in every terminal:

```powershell
Remove-Item Env:DATABASE_URL
```

```bash
unset DATABASE_URL
```

These commands resume the original `.env` value; restore a previous explicit
environment value instead if you had one. Restart services, and use psql's
`-d live_lab` again. The scratch database remains available for future drills.

Optional ordering extension: delay one entity event and let a higher version arrive first.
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

## Questions and expected answers

Read [worker.py](../../src/live_lab/worker.py) in `claim` -> `deliver_once` ->
`finish` order. The [crash script](../../examples/crash_after_send.py) omits the
last step; the [receiver projection](../../examples/receiver_projection.py) shows
how audit and business state can commit together. See the
[script guide](../../docs/script-guide.md) and [answer sheet](../../docs/answers.md).

**Question:** What happens if the receiver commits but the worker dies before
acknowledging, or the HTTP response times out?

**Expected answer:** The sender cannot infer that the remote commit failed. After
a crash without acknowledgment, the pending row can be reclaimed when its lease
expires. A caught timeout instead calls `finish` with an error, clears the lease
and schedules a retry after backoff. Both paths send the same delivery key again.
The baseline receiver retains one receipt because
that key is unique. A business receiver must commit deduplication and its effect
together to prevent applying the effect twice. This is at-least-once transport;
it is not a guarantee of exactly-once HTTP effects. The timeout drill can commit a
receipt after the sender has stopped waiting.

**Question:** Do `SKIP LOCKED`, lease tokens and event versions solve the same problem?

**Expected answer:** No. Row locking plus `SKIP LOCKED` lets workers claim different
available rows without waiting on each other. A committed lease reserves work while
HTTP runs without an open database transaction. Its token prevents a worker whose
row has been reclaimed under a new token from acknowledging the new owner's work.
Neither enforces per-entity delivery order; source version guards protect current
state when messages arrive out of order.

**Question:** What happens after repeated 500 responses, and what makes replay safe?

**Expected answer:** Completed failed attempts schedule delays and leave the row
pending until the fifth failed attempt marks it dead. Restore the receiver, inspect
the identified row and error, then use the runbook's reviewed replay procedure.
Keep the same event/delivery identity so a prior remote success can be deduplicated.
Do not create a new identity merely to bypass duplicate protection.

**Question:** Why does the projection example end with two audit rows and version 2?

**Expected answer:** Versions 2 and 1 are distinct events, so both enter the audit.
Only a greater version can update state, leaving version 2 current. An identical
retry adds nothing and a conflicting same-key retry raises an error. Removing the
guard lets late version 1 rewind state, causing the demonstration's assertion to
fail. Equal versions with different keys retain the first projection.
