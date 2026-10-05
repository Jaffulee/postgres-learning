# 08 - Partition and retain event history

[Previous](../07-reads/README.md) | [Index](../INDEX.md) | [Next](../09-operations/README.md)

Prerequisite: module 07. Predict which partitions a month-bounded query visits.
Run `live-lab sql sql/partition_lab.sql`. This creates independent October/November
2026 partitions; reruns append extra lab rows. The pipeline's events remain unchanged.
Expect only October scanned for the bounded query, subject to the printed plan.

Break in psql, one statement at a time:

```sql
\set VERBOSITY verbose
INSERT INTO course.partition_events(received_at,event_key,payload)
VALUES ('2026-12-01 00:00:00+00','december-example','{}');
```

Expect `23514`, no partition found, on the first run. If you already created the
December partition, use the next missing month with matching boundaries instead.
Create the next partition before arrivals, then rerun the INSERT:

```sql
CREATE TABLE IF NOT EXISTS course.partition_events_dec PARTITION OF course.partition_events
FOR VALUES FROM ('2026-12-01 00:00:00+00') TO ('2027-01-01 00:00:00+00');
INSERT INTO course.partition_events(received_at,event_key,payload)
VALUES ('2026-12-01 00:00:00+00','december-example','{}');
SELECT tableoid::regclass,event_key FROM course.partition_events
WHERE received_at='2026-12-01 00:00:00+00';
```

The successful insert belongs to `course.partition_events_dec`; reruns add rows.
Explain how a missing-partition alert and creation schedule would operate.
Consider receipt-time partitioning versus
event-time late arrivals and clock skew. A default partition helps availability but
needs monitoring and maintenance before attaching new ranges.

Unique keys on partitioned tables must include all partition-key columns. Adding
`UNIQUE(event_key)` alone to this table fails. `(received_at,event_key)` permits the
same key at different times: it does not ensure global ingestion idempotency.
Design a separate unpartitioned dedup registry with a documented retention horizon.
Deleting that registry expires duplicate protection. Account for concurrent retries,
content comparisons and FK dependencies during retention.

Optional retention extension (scratch table only): detach October in psql, verify it remains
queryable independently and is absent from parent queries. Export and check row
counts before considering deletion. Compare locks and elapsed time with batched
DELETE. Investigate DETACH CONCURRENTLY restrictions rather than assuming lock-free
maintenance. Keep unacknowledged events/outbox dependencies through recovery windows.

Complete with a partition schedule, late-event policy, dedup lifetime and recovery
story. Partitioning is justified by measured pruning/maintenance benefit, not row
count alone. Read [partitioning](https://www.postgresql.org/docs/18/ddl-partitioning.html).
