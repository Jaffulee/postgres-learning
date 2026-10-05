# 04 - Observe MVCC, locks and deadlocks

[Previous](../03-ingestion/README.md) | [Index](../INDEX.md) | [Next](../05-delivery/README.md)

Prerequisite: module 03. Open **two** psql terminals with
`docker compose exec postgres psql -U learner -d live_lab`.
Create a dedicated scratch table in session A:

```sql
CREATE TABLE IF NOT EXISTS course.accounts(id integer PRIMARY KEY,balance integer NOT NULL);
INSERT INTO course.accounts VALUES (1,100),(2,100) ON CONFLICT DO NOTHING;
BEGIN;
UPDATE course.accounts SET balance=balance-1 WHERE id=1;
```

Predict B's read and update. In B run a SELECT: it sees committed data without
waiting. Then `BEGIN; UPDATE course.accounts SET balance=balance+1 WHERE id=1;`:
it blocks. From a third terminal run diagnostics. A commits; B proceeds and commits.
Explain why `balance=balance+1` differs from reading a value into Python then writing
a previously computed number. Verify final balance.

Snapshot experiment: B begins REPEATABLE READ and selects balance. A updates and
commits. B selects again: unchanged snapshot. Repeat at READ COMMITTED: each statement
gets a new snapshot. Roll back B between experiments.

Break with a deadlock: A begins and updates id=1; B begins and updates id=2; A updates
id=2 and waits; B updates id=1. One receives `40P01`; roll back the aborted transaction,
then commit or roll back the survivor. Fix by locking rows in a consistent order.

Retry exercise: treat `40001` and `40P01` as candidates for bounded jittered retries
of the **whole transaction**, preserving idempotency. Roll back first. Do not retry
every SQL error, validation error, or partial transaction blindly.

Complete when you can explain snapshots, blocked writers, aborted transaction state
and why long transactions hurt vacuum. Read [MVCC](https://www.postgresql.org/docs/18/mvcc.html)
and [locks](https://www.postgresql.org/docs/18/explicit-locking.html).
