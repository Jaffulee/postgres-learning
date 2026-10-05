# 03 - Atomic ingestion, retries and late events

[Previous](../02-safe-sql/README.md) | [Index](../INDEX.md) | [Next](../04-concurrency/README.md)

Prerequisite: modules 01-02; PostgreSQL running. Predict table counts when a push
is repeated ten times and when an event arrives after a higher-version event.

```powershell
python examples/ingestion.py
```

The script writes version 2, replays it, writes late version 1, tries a conflicting
replay and deliberately rolls back a version 3 transaction. Expect two events and
two outbox rows, with projection version 2. Each run uses a new entity and keys.
Read [ingest](../../src/live_lab/events.py) to locate the single transaction.

For actual HTTP pushes start ingest, receiver and worker; then:

```powershell
live-lab push --count 100 --rate 20 --duplicate-every 10
live-lab sql sql/diagnostics.sql
```

Expect 100 unique events and 100 outbox rows for this run, despite duplicate calls.
Rate is a paced unique-event rate, not a benchmark claim. JSON bodies over 64 KiB
are rejected. Wrong types and timezone-free timestamps return 400; unavailable
database returns 503. Producers must retain the same key and content when retrying.

Break: change one payload while keeping source/key. Explain why silent DO NOTHING
would conceal inconsistent upstream retries. Fix by generating the right event key
or correcting the upstream source, never by changing the stored event.

Choose a policy for equal-version different-content events: reject, quarantine or
first arrival. The baseline keeps the first projection but retains/delivers both.
Complete when rollback leaves no partial event/projection/outbox and a late event
does not rewind state. Read [ON CONFLICT](https://www.postgresql.org/docs/18/sql-insert.html).
