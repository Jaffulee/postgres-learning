# 01 - Model live events and current state

[Previous](../00-setup/README.md) | [Index](../INDEX.md) | [Next](../02-safe-sql/README.md)

Prerequisite: initialized schema. Read [schema SQL](../../sql/001_schema.sql).
Predict why event history and a current-state projection are separate tables.

```powershell
live-lab sql sql/read_events.sql
```

Use psql to inspect constraints and timestamps:

```sql
SELECT source,event_key,entity_id,version,occurred_at,received_at,payload
FROM course.events ORDER BY id DESC LIMIT 5;
SELECT conname,pg_get_constraintdef(oid) FROM pg_constraint
WHERE conrelid='course.events'::regclass;
```

Typed columns support integrity and predictable indexes; JSONB preserves flexible
payloads. `timestamptz` represents instants, with display controlled by session zone.
Receipt time measures pipeline arrival; event time describes the external occurrence.
The source sequence governs the projection: clock skew cannot reverse it.

Break in psql, outside `BEGIN`, one statement at a time:

```sql
\set VERBOSITY verbose
INSERT INTO course.events(source,event_key,entity_id,version,occurred_at,payload)
VALUES ('model-lab','invalid-version','example-order',0,now(),'{}');
INSERT INTO course.events(source,event_key,entity_id,version,occurred_at,payload)
VALUES ('model-lab','invalid-payload','example-order',1,now(),'[]');
INSERT INTO course.events(source,entity_id,version,occurred_at,payload)
VALUES ('model-lab','example-order',1,now(),'{}');
```

The first two fail with check violation `23514`; the third fails with NOT NULL
violation `23502`. None inserts a row. Identity sequences may still advance on a
failed INSERT; IDs are not gapless counters. Fix by supplying valid fields, not
weakening constraints. Prove the fixed insert without retaining extra lab data:

```sql
BEGIN;
INSERT INTO course.events(source,event_key,entity_id,version,occurred_at,payload)
VALUES ('model-lab','fixed-'||txid_current(),'example-order',1,now(),'{}')
RETURNING id,version,payload;
ROLLBACK;
```

Optional design extension: specify order status transitions, schema_version validation and
whether unknown fields are retained. Store money as numeric or integer minor units,
never floating-point approximations. Add a reference table for allowed sources and
explain its FK cost under ingestion. JSONB does not replace relational constraints.

Complete when you can explain PK, unique, FK, check constraints and payload migration
policy. Read [constraints](https://www.postgresql.org/docs/18/ddl-constraints.html)
and [JSONB](https://www.postgresql.org/docs/18/datatype-json.html).

## Questions and expected answers

Follow [001_schema.sql](../../sql/001_schema.sql) for keys and constraints, then
[read_events.sql](../../sql/read_events.sql) for history and current-state reads.
The [script guide](../../docs/script-guide.md) describes both result sets;
the [answer sheet](../../docs/answers.md) collects these checkpoints.

**Question:** Why separate event history from current state, and why keep typed
fields alongside JSONB?

**Expected answer:** History preserves accepted events for audit and replay;
current state makes the latest known version cheap to read. Typed source, key,
version and timestamp fields support database constraints and predictable query
indexes. JSONB retains flexible payload fields, but does not automatically enforce
their business meaning. Validate payload versions and status rules deliberately.

**Question:** Which time determines the latest state?

**Expected answer:** Neither receipt time nor event time does: the source's
version determines state in this baseline. A delayed version 1 must not replace
version 2. `occurred_at` describes the source occurrence and `received_at` arrival;
different clocks and delays make those times unsuitable as an assumed sequence.

**Question:** What do the failed inserts prove, and what does each key protect?

**Expected answer:** Version 0 and an array payload violate checks (`23514`);
omitting the event key violates NOT NULL (`23502`). A primary key identifies a
row, `(source,event_key)` uniqueness prevents duplicate event identities, and
foreign keys prevent state/outbox references to nonexistent events. Failed inserts
retain no row, although generated IDs can have gaps. A reference table can constrain
sources but adds lookup/locking work to ingestion; measure that cost.
