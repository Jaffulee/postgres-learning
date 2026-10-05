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
