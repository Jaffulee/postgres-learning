# 03 - Atomic ingestion, retries and late events

[Previous](../02-safe-sql/README.md) | [Index](../INDEX.md) | [Next](../04-concurrency/README.md)

Prerequisite: modules 01-02; PostgreSQL running. Predict table counts when a push
is repeated ten times and when an event arrives after a higher-version event.

```powershell
python examples/ingestion.py
```

The [script](../../examples/ingestion.py) writes version 2, replays it, writes late version 1, tries a conflicting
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

Break: the script already retries version 2 with `payload={"status": "different"}`
while keeping its source/key. Inspect the printed `conflict` error. Change that
payload again and confirm rejection. A retry must repeat the original content;
a genuinely new event needs a new key. Correct the producer rather than rewriting
stored history. The checkpoint below explains why merely ignoring the conflict
would hide this producer mistake.

Choose a policy for equal-version different-content events: reject, quarantine or
first arrival. The baseline keeps the first projection but retains/delivers both.
Complete when rollback leaves no partial event/projection/outbox and a late event
does not rewind state. Read [ON CONFLICT](https://www.postgresql.org/docs/18/sql-insert.html).

## Questions and expected answers

Use [ingestion.py](../../examples/ingestion.py) alongside
[events.py](../../src/live_lab/events.py): follow `ingest`'s insert, duplicate
comparison, version guard and outbox insert. See the
[script guide](../../docs/script-guide.md) and [answer sheet](../../docs/answers.md).

**Question:** Why would silent `ON CONFLICT DO NOTHING` hide an inconsistent retry?

**Expected answer:** Suppose key K first means `status=paid`, then the producer
reuses K with `status=cancelled`. The unique key prevents a second row, but
`DO NOTHING` alone does not compare the bodies. Returning success without that
comparison would make the producer believe its changed event was accepted while
the database still stores `paid`. `ingest` therefore compares entity, version,
occurrence time and payload on the duplicate path: identical content returns the
original ID; changed content raises an error. The SQL clause is safe here because
the application performs that extra check.

**Question:** What survives identical retries, late events and the injected rollback?

**Expected answer:** Repeating one event ten times creates one event and one outbox
row. A distinct late version 1 is retained and queued but cannot replace current
version 2. In the script, the version 3 exception rolls back its event, projection
change and outbox together: the final entity has two events, two outbox rows and
state version 2. A successful ingest result inside an outer transaction is not
durable until that outer transaction commits.

**Question:** What happens to equal versions under different keys?

**Expected answer:** Both are accepted as distinct history and delivery work;
the greater-version condition leaves the first projection unchanged. Equal versions
with differing content need an explicit business policy. Rejecting or quarantining
them requires added validation/tests; arrival order is the baseline's policy.
