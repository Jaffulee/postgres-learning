# 04 - Observe MVCC, locks and deadlocks

[Previous](../03-ingestion/README.md) | [Index](../INDEX.md) | [Next](../05-delivery/README.md)

Prerequisite: module 03. Open **two** psql terminals with
`docker compose exec postgres psql -U learner -d live_lab`.
Run `\set VERBOSITY verbose` in both psql sessions to show SQLSTATEs on errors.
Keep shell commands in a third activated terminal. Perform each labelled step in
order, one block at a time; a waiting session cannot accept its next block yet.

## Core: blocked writers

In session A, create a scratch table and record its committed starting balances
(a rerun preserves rows rather than resetting them):

```sql
CREATE TABLE IF NOT EXISTS course.accounts(id integer PRIMARY KEY,balance integer NOT NULL);
INSERT INTO course.accounts VALUES (1,100),(2,100) ON CONFLICT DO NOTHING;
SELECT * FROM course.accounts ORDER BY id;
BEGIN;
UPDATE course.accounts SET balance=balance-1 WHERE id=1;
```

Predict B's read and update. In session B:

```sql
SELECT balance FROM course.accounts WHERE id=1;
BEGIN;
UPDATE course.accounts SET balance=balance+1 WHERE id=1;
```

The SELECT sees the committed starting balance; the UPDATE waits. From the third
shell terminal run `live-lab sql sql/diagnostics.sql` and locate the blocking PID.
In session A run `COMMIT;`. B's UPDATE proceeds; then in session B:

```sql
COMMIT;
SELECT * FROM course.accounts ORDER BY id;
```

The two changes cancel: id 1 returns to the recorded starting balance. Explain why
`balance=balance+1` differs from reading into Python and writing a stale number.

## Core: snapshots in two isolation levels

In session B:

```sql
BEGIN ISOLATION LEVEL REPEATABLE READ;
SELECT balance FROM course.accounts WHERE id=1;
```

In session A (autocommit, no open BEGIN):

```sql
UPDATE course.accounts SET balance=balance+1 WHERE id=1;
```

Back in session B:

```sql
SELECT balance FROM course.accounts WHERE id=1;
ROLLBACK;
SELECT balance FROM course.accounts WHERE id=1;
```

B's in-transaction SELECT is unchanged; its SELECT after rollback sees A's increment.
Repeat those same steps with `BEGIN ISOLATION LEVEL READ COMMITTED;`: B's second
in-transaction SELECT now sees the increment too. Each statement has a new snapshot.

## Core failure: deadlock and recovery

Ensure both sessions are outside transactions. Follow this order:

1. Session A: `BEGIN; UPDATE course.accounts SET balance=balance+1 WHERE id=1;`
2. Session B: `BEGIN; UPDATE course.accounts SET balance=balance+1 WHERE id=2;`
3. Session A: `UPDATE course.accounts SET balance=balance+1 WHERE id=2;` (waits).
4. While A waits, session B: `UPDATE course.accounts SET balance=balance+1 WHERE id=1;`.

One session receives `40P01`; the survivor proceeds. Run `ROLLBACK;` in **both**
sessions after statements finish so this drill retains neither attempted change.
The victim's earlier successful UPDATE was rolled back too. Record which session
lost and the SQLSTATE. Fix: repeat with both transactions locking id 1 before id 2;
B will wait on its first UPDATE, so commit A before issuing B's second UPDATE.
Roll back B afterwards. Explain waiting versus a circular dependency.

If a waiting experiment goes wrong, Ctrl+C cancels the current statement, then
`ROLLBACK;` ends its transaction. Roll back the other session too before restarting.

Optional retry extension: treat `40001` and `40P01` as candidates for bounded jittered retries
of the **whole transaction**, preserving idempotency. Roll back first. Do not retry
every SQL error, validation error, or partial transaction blindly.

Optional worked solution: `python examples/transaction_retry.py`. Predict the
final balance before running. The [example](../../examples/transaction_retry.py)
creates a separate scratch table and a unique row per run. A competing session
commits between the first read and write, forcing `40001`. Expect one rolled-back
attempt followed by `final balance: 2`; both increments are preserved. The retry
starts a fresh SERIALIZABLE transaction each time on an idle autocommit connection.
Break: edit the demonstration's call to
`retry_transaction(conn, increment, max_attempts=1)` and observe the error; the failed write rolls
back while the competitor's increment survives. Keep external effects outside
retry callbacks. Tests also check retry exhaustion and nonretryable errors.
Guidance checked 2026-10-05 against
[serialization failure handling](https://www.postgresql.org/docs/18/mvcc-serialization-failure-handling.html).

Complete when you can explain snapshots, blocked writers, aborted transaction state
and why long transactions hurt vacuum. Read [MVCC](https://www.postgresql.org/docs/18/mvcc.html)
and [locks](https://www.postgresql.org/docs/18/explicit-locking.html).

## Questions and expected answers

[diagnostics.sql](../../sql/diagnostics.sql) lists waiting sessions and their
blocking PIDs. [transaction_retry.py](../../examples/transaction_retry.py) shows
a whole-transaction retry with bounded attempts. See the
[script guide](../../docs/script-guide.md) and [answer sheet](../../docs/answers.md).

**Question:** Why does B's SELECT return while its UPDATE waits, and why use
`balance=balance+1` instead of writing a value previously read into Python?

**Expected answer:** A normal SELECT reads a committed row version without waiting
for A's uncommitted change. The UPDATE needs the row lock held by A. After A commits,
B's Read Committed update applies its increment to the updated row. Reading 100
into Python and later writing 101 can overwrite someone else's increment. Use an
atomic update, explicit locking or a checked version with a deliberate retry policy.

**Question:** What differs between the two snapshot experiments?

**Expected answer:** Repeatable Read keeps the snapshot established by the first
query, so B's second read still sees the earlier balance. Once B ends that transaction,
a new read sees A's commit. Read Committed gives each statement a new snapshot,
so B's second in-transaction read sees A's committed increment.

**Question:** How is a deadlock different from waiting, and what should be retried?

**Expected answer:** A waiter can proceed when its blocker releases a lock. A
deadlock is a cycle: A needs B's lock while B needs A's. PostgreSQL aborts a victim
with `40P01`; that transaction's earlier changes are lost too. End the aborted
transaction with rollback and, where appropriate, retry the entire unit with a
bounded delay. Consistent lock ordering avoids this drill's cycle. A `40001`
serialization failure likewise requires a fresh transaction and new reads;
retrying only its last statement keeps the wrong assumptions. External HTTP
effects cannot be rolled back, so keep them outside a retried callback.

**Question:** What does the retry example prove, and why avoid long transactions?

**Expected answer:** The competitor commits one increment; the first attempt fails;
the fresh attempt reads that increment and adds another, ending at 2. With one
allowed attempt the error propagates and only the competitor's increment survives.
Long transactions can hold locks and old snapshots, delaying other work and
preventing vacuum from reclaiming versions still needed by those snapshots.
