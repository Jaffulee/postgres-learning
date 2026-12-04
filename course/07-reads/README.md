# 07 - Serve applications with measured reads

[Previous](../06-scale/README.md) | [Index](../INDEX.md) | [Next](../08-retention/README.md)

Prerequisites: completed [setup](../00-setup/README.md), an activated Python
environment and a reachable local PostgreSQL database. Run from repository root.

## Required: diagnose and fix an expensive feed query

An application needs the latest 50 events for entity 42. Without a supporting
index, PostgreSQL searches 100,000 rows to find 100 matches, then sorts the matches.
Predict the plan, then run this bounded, self-contained lab:

```powershell
live-lab sql sql/index_optimization.sql
```

The script creates exactly 100,000 synthetic rows across 1,000 entities in a
temporary table, runs `ANALYZE`, prints a labelled baseline plan, adds a B-tree,
then prints the improved plan, index size and 50 result rows. Statements execute
sequentially in one connection even though the CLI sends one query message.
Temporary objects disappear on connection close; each CLI rerun starts fresh
without changing course tables.

| Observation | Before index | After index |
| --- | --- | --- |
| Total / matching rows | 100,000 / 100 | unchanged |
| Typical access path | `Seq Scan`, about 99,900 rows removed by filter | `Index Scan` with `Index Cond: (entity_id = 42)` |
| Ordering work | explicit `Sort` (often top-N heapsort) | usually no separate `Sort` |
| Results | 50 newest matching events | same 50 events |
| Storage | no secondary index | printed `index_size` |

Record estimates, actual rows, buffers and execution time in your
[evidence notes](../../docs/evidence-template.md). Temporary tables show **local**
buffers, unlike shared buffers on permanent tables. Expect less scanning after
indexing, but do not require a particular latency or speedup: cache state, hardware
and planner costs matter. Investigate unexpected plans rather than forcing scans.

The index `(entity_id, received_at DESC, id DESC)` first narrows the scan with
equality on the leading entity column. Its remaining columns supply the requested
order, so `LIMIT 50` can stop early. `id` breaks timestamp ties. An ascending
index on these same columns can also satisfy this query by scanning backward
within the fixed entity; explicit `DESC` documents the intended feed order.

**Break and fix:** copy the script, using your shell:

```powershell
Copy-Item sql/index_optimization.sql artifacts/index_wrong.sql
```

```bash
cp sql/index_optimization.sql artifacts/index_wrong.sql
```

Edit the copy and replace only the `CREATE INDEX` statement with:

```sql
CREATE INDEX index_lab_feed ON index_lab_events (entity_id);
```

Run `live-lab sql artifacts/index_wrong.sql`. Predict whether filtering improves
and whether sorting remains. This index finds matching entities but does not
supply timestamp/ID order. Restore the three-column index and explain the change.
Keep experiments on the temporary table.

Acceptance: save both plans, index size and the wrong-index plan; explain which
scanning and sorting work each index removes. Confirm 100 matching rows and 50
returned rows. Explain the storage and insert/update/delete costs of maintaining
an index, even when it improves this read.

## Optional: keyset pagination and larger workload comparisons

Prerequisite: at least 100,000 generated measurements for two 50-row pages per entity
(`live-lab generate --rows 100000`). Predict the plan for one entity's latest 50
rows before adding an index. Run `live-lab sql sql/benchmark.sql`; record estimates,
actual rows, buffers, timings and index sizes before/after the B-tree.
The BRIN range uses the last tenth of the dataset's timestamp span, so it remains
useful after a pause between labs. Record the span and selected row count; a chosen
plan is evidence to explain, not a guaranteed index scan.
Reruns retain indexes; a true baseline requires a fresh scratch table/database.

Read the first page in psql:

```sql
SELECT id,received_at,payload FROM course.measurements
WHERE entity_id=42 ORDER BY received_at DESC,id DESC LIMIT 50;
```

Read a second page in psql, substituting the first page's last row's cursor values:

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

For write-cost measurements, compare the same bounded generator row count and
batch size before/after an index in a dedicated scratch dataset. Record rows/second
and relation sizes; repeat trials and account for cache state and dataset growth.
Never remove application indexes to run a benchmark. Complete optional extensions
with a stable cursor example and three justified plan comparisons.

## Reading and supplementary practice

Official PostgreSQL 18 guidance verified **2026-10-05**:

- [EXPLAIN](https://www.postgresql.org/docs/18/using-explain.html): identify scan,
  filter, sort, estimates and actual work in saved plans.
- [Multicolumn indexes](https://www.postgresql.org/docs/18/indexes-multicolumn.html):
  explain the feed index's leading equality column.
- [Indexes and ORDER BY](https://www.postgresql.org/docs/18/indexes-ordering.html):
  explain ordered retrieval with `LIMIT` and backward scans.
- [BRIN](https://www.postgresql.org/docs/18/brin.html): prepare for the optional
  timestamp-range comparison.
- [Temporary tables](https://www.postgresql.org/docs/18/sql-createtable.html):
  understand session lifetime and explicit `ANALYZE` in this lab.

Use [PostgreSQL Exercises](https://pgexercises.com/) for supplementary filtering
and sorting practice before interpreting the plans here.

## Questions and expected answers

[index_optimization.sql](../../sql/index_optimization.sql) labels the before/after
plans and prints results from a fresh temporary dataset.
[benchmark.sql](../../sql/benchmark.sql) instead changes persistent measurements
indexes. See the [script guide](../../docs/script-guide.md) and
[answer sheet](../../docs/answers.md).

**Question:** What work does the feed index remove, and why is an entity-only index
an incomplete fix?

**Expected answer:** The leading entity column narrows the scan to matching rows;
timestamp and ID columns supply the requested newest-first order. The query can
stop after 50 rows. An entity-only index can find the 100 matches but still needs
to sort them. The initial plan usually scans/filter-removes many unrelated rows
and sorts. Save your actual plans: a particular scan or millisecond speedup is
not an acceptance requirement. `EXPLAIN ANALYZE` executes the query but prints the
plan; the last SELECT prints the 50 actual results.

**Question:** What does the faster read cost on writes?

**Expected answer:** The index consumes disk and must reflect inserts/deletes and
relevant updates, adding maintenance, WAL and I/O work. Measure write rates and
relation sizes with equivalent scratch datasets. A useful index is justified by
the workload; indexing every field automatically can make ingestion more costly.

**Question:** Why does a keyset cursor include both timestamp and ID, and can it
serve as a reliable change stream by itself?

**Expected answer:** The unique ID breaks timestamp ties, so the next-page comparison
does not discard equally timed rows. It seeks past the cursor instead of counting
through a deep OFFSET. Concurrent arrivals/backfills and commits can still change
what a live traversal sees; a largest-seen ID is not commit ordering. Reliable
change capture needs a protocol such as logical decoding or reconciliation.

**Question:** When might BRIN or a JSON expression index help?

**Expected answer:** BRIN summarizes physical page ranges, is small and lossy, and
works best when timestamps correlate with physical order; matching ranges require
row rechecks. A JSON expression filter is a different access pattern from the typed
entity feed and may need its own justified expression index or a typed hot column.
Inspect actual selectivity, buffers and plans; small tables or broad queries can
reasonably use sequential scans. A covering index also needs visibility-map support
to avoid heap reads, and including large payloads increases storage/write costs.
