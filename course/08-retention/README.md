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

## Questions and expected answers

[partition_lab.sql](../../sql/partition_lab.sql) creates separate history and two
monthly partitions; it appends 10,000 rows each run without changing the pipeline.
See the [script guide](../../docs/script-guide.md) and
[answer sheet](../../docs/answers.md).

**Question:** Why does the October query skip November, and how should missing
partitions be prevented?

**Expected answer:** The query's timestamp bounds exclude November's range, so
partition pruning can leave only October in the plan. Check the actual plan. An
arrival outside all existing ranges fails (`23514` in this exercise). Schedule
creation ahead of the next boundary, monitor that future ranges exist, and alert
on routing failures. Receipt-time partitions simplify arrival routing; event-time
partitions need a policy for late events and clock skew. A default partition avoids
some insert failures but needs monitoring and cleanup before attaching new ranges.

**Question:** Why is `(received_at,event_key)` not enough to deduplicate retries?

**Expected answer:** A retry with a changed receipt timestamp can use the same key
in a different partition. Uniqueness including that timestamp therefore does not
protect the original global identity. A separate unpartitioned registry can enforce
source/key identity and compare stored content across partitions. Retain it for a
documented replay horizon; deleting a registry entry allows that identity to be
accepted again. Define what happens to older replays rather than promising permanent
duplicate protection after deleting the evidence.

**Question:** Is detaching a partition the same as deleting its rows?

**Expected answer:** No. A detached table remains independently queryable but no
longer appears through the parent. Export and verify its data before any deletion,
and retain information needed by outbox/FK dependencies and recovery windows.
Compare maintenance locks and time with batched DELETE in a scratch dataset;
`DETACH CONCURRENTLY` has restrictions and is not a promise of lock-free maintenance.
