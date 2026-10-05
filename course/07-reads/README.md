# 07 - Serve applications with measured reads

[Previous](../06-scale/README.md) | [Index](../INDEX.md) | [Next](../08-retention/README.md)

Prerequisite: at least 100,000 generated measurements for two 50-row pages per entity
(`live-lab generate --rows 100000`). Predict the plan for one entity's latest 50
rows before adding an index. Run `live-lab sql sql/benchmark.sql`; record estimates,
actual rows, buffers, timings and index sizes before/after the B-tree.
The BRIN range uses the last tenth of the dataset's timestamp span, so it remains
useful after a pause between labs. Record the span and selected row count; a chosen
plan is evidence to explain, not a guaranteed index scan.
Reruns retain indexes; a true baseline requires a fresh scratch table/database.

Read a second page in psql, substituting the last row's cursor values:

```sql
SELECT id,received_at,payload FROM course.measurements
WHERE entity_id=42 AND (received_at,id) < ('YOUR_LAST_TIMESTAMP'::timestamptz,YOUR_LAST_ID)
ORDER BY received_at DESC,id DESC LIMIT 50;
```

The timestamp plus unique ID prevents ties skipping rows. Compare deep OFFSET
pagination to this seek query. A live feed is not a fixed snapshot: new arrivals,
backfills and concurrent commits affect traversal. A commit-late lower identity may
appear after a cursor passes it. Reliable CDC requires a deliberate protocol, such
as logical decoding or overlap/reconciliation; a largest-seen ID alone is insufficient.

Compare BRIN and B-tree for broad timestamp ranges. BRIN is small and lossy and works
best when physical row order correlates with the indexed value. Check correlation
in `pg_stats`; inject shuffled event times and compare plans. Small/high-selectivity
datasets may choose sequential scans. Do not force an index and declare victory.

Break: add an unbounded query or `WHERE payload->>'value'='42'`; inspect its plan.
Fix by choosing typed hot fields or a justified expression index. Compare write
throughput and size after adding indexes. GIN is an optional JSON containment exercise;
do not index every payload automatically. Covering indexes can avoid heap reads only
when visibility map conditions permit; JSON payload INCLUDE may be expensive.

Complete with a stable cursor example and three justified plan comparisons.
Read [EXPLAIN](https://www.postgresql.org/docs/18/using-explain.html) and
[BRIN](https://www.postgresql.org/docs/18/brin.html).
