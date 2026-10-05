# Debugging runbook

[Index](../course/INDEX.md) | [Operations](../course/09-operations/README.md)

1. Capture UTC time, source/event key, Lambda request ID, deployment version, database
   name, SQLSTATE and transaction phase. Never log passwords, full DSNs or raw payloads.
2. Run `live-lab sql sql/diagnostics.sql`. Separate blocked SQL, idle-in-transaction,
   connection exhaustion, old statistics, missing partitions and receiver failures.
3. For duplicate reports, find the event by source/key; compare fields, count outbox
   rows, and inspect the receiver receipt before retrying.
4. Compare oldest due age, worker claim rate and HTTP failures. Queue count alone
   cannot distinguish a stopped worker from a slow receiver.
5. Reproduce a bounded representative read with `EXPLAIN (ANALYZE,BUFFERS)`.
   ANALYZE executes the query: do not casually analyse a write.
6. Identify blockers with `pg_blocking_pids`; determine ownership before cancelling.
7. Fix the cause before replaying a dead row. In a scratch database:

```sql
UPDATE course.outbox SET status='pending',attempts=0,available_at=clock_timestamp(),
    lease_token=NULL,lease_until=NULL,last_error=NULL
WHERE id=YOUR_REVIEWED_ID AND status='dead';
```

Preserve an audit record before replaying. On RDS restore to a **new** instance,
verify invariants and then plan endpoint cutover. Keep redacted incident notes in
`artifacts/` locally. Never rewrite event history to hide a failure.
