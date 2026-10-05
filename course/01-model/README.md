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

Break in psql (one statement at a time): insert a version of zero or a JSON array
as payload, supplying all other required fields. Expect check violation `23514`.
Insert an event with a missing key and observe NOT NULL rather than a Python check.
Fix by supplying valid fields, not by weakening constraints.

Design exercise: specify order status transitions, schema_version validation and
whether unknown fields are retained. Store money as numeric or integer minor units,
never floating-point approximations. Add a reference table for allowed sources and
explain its FK cost under ingestion. JSONB does not replace relational constraints.

Complete when you can explain PK, unique, FK, check constraints and payload migration
policy. Read [constraints](https://www.postgresql.org/docs/18/ddl-constraints.html)
and [JSONB](https://www.postgresql.org/docs/18/datatype-json.html).
