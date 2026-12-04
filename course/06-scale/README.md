# 06 - Store frequently appended data efficiently

[Previous](../05-delivery/README.md) | [Index](../INDEX.md) | [Next](../07-reads/README.md)

Prerequisites: ingestion and delivery labs; free disk space. Predict how batching
changes transaction overhead, WAL volume and recovery scope. Storage generation
uses a separate table and never enqueues API calls.

```powershell
live-lab generate --rows 10000 --batch 1000
live-lab sql sql/diagnostics.sql
```

Rows stream through COPY, with one committed transaction per bounded batch. Memory
does not grow with total row count. Record elapsed seconds, total rows and disk size.
For the core batch comparison, repeat the same 10,000-row run with `--batch 100`.
Both append rows: record the added 10,000 rows per run, current total size, timings
and the earlier/later cache state. This first comparison illustrates transaction
overhead; rigorous benchmarking needs separate equivalent scratch datasets.
Optional volume extension: repeat at 100,000; only after measuring free disk and
impact opt into:

```powershell
live-lab generate --rows 1000000 --batch 10000
```

The table accumulates rows between runs. Use a new scratch database or an explicitly
reviewed `TRUNCATE course.measurements` between comparable runs. Budget WAL, indexes
and transient growth as well as payload size. Avoid durability-disabling shortcuts.

Optional implementation extension: compare batch sizes 100/1,000/10,000 and implement parameterised INSERT
with the same dataset, commit frequency and constraints. COPY benchmarks storage;
they do not measure HTTP validation or atomic event/outbox cost.

Optional mixed-load extension: while pushing at 20/100 events per second, run module 07's bounded reads
and sample diagnostics every five seconds. Measure actual throughput, read p95,
oldest due age and HTTP errors. Increase rate gradually, stop when backlog grows
without recovery. The bundled generator is paced, sequential and not a saturation
load tester; extend it with bounded concurrent clients rather than unlimited threads.

Core failure exercise: in psql use a temporary scratch table. Lines after COPY are
data at the COPY prompt, not SQL; `\.` ends that input. Run each batch separately:

```sql
CREATE TEMP TABLE copy_batch_evidence(value integer);
BEGIN;
COPY copy_batch_evidence FROM STDIN;
1
2
\.
COMMIT;
SELECT count(*) FROM copy_batch_evidence;
```

Expect two committed rows. Now inject a bad integer in the next batch:

```sql
BEGIN;
COPY copy_batch_evidence FROM STDIN;
3
bad-integer
\.
ROLLBACK;
SELECT count(*) FROM copy_batch_evidence;
```

Expect a conversion error and still two rows: the second batch's valid row 3 is
rolled back with its bad row, while the first batch survives. If psql is still at
the COPY prompt, type `\.` before `ROLLBACK;`. Explain restart keys/checkpoints
for a real import. The temporary evidence table disappears when psql closes.
Complete the core lab with an evidence table comparing the two 10k batch runs and
an explanation of batch rollback. Add volume/read-pressure evidence only for the
optional extensions you attempt.
Read [COPY](https://www.postgresql.org/docs/18/sql-copy.html).

## Questions and expected answers

The `generate` branch in [cli.py](../../src/live_lab/cli.py) creates measurements,
then opens one transaction and COPY stream per batch. It creates no outbox work.
[diagnostics.sql](../../sql/diagnostics.sql) reports relation sizes. See the
[script guide](../../docs/script-guide.md) and [answer sheet](../../docs/answers.md).

**Question:** Why compare batch sizes, and is a larger batch always better?

**Expected answer:** Larger batches amortize transaction/commit overhead across
more rows. They also make each rollback and retry larger and can increase latency
and resource pressure. COPY still generates WAL for durable logged tables; batching
does not make that cost disappear. Measure elapsed time and growth rather than
assuming a fixed speedup or WAL reduction. The generator produces rows one at a
time, so memory does not grow with the requested total.

**Question:** Why does the bad COPY batch leave two rows, and where should an import
checkpoint advance?

**Expected answer:** The first batch committed rows 1 and 2. The second transaction
fails while reading `bad-integer`, so rolling it back discards row 3 as well. A real
import advances its durable checkpoint only after the corresponding batch commits
(ideally atomically with imported rows). Restart from the last committed checkpoint,
preserve source keys and make replays idempotent if the commit outcome is ambiguous.
Generating fresh keys on restart would turn retries into extra rows.

**Question:** What can these timings tell us about API ingestion performance?

**Expected answer:** They measure storage generation through COPY, not HTTP parsing,
validation, event deduplication, projection updates or delivery. Both 10k runs append
data, so note dataset growth and cache state. Fairer comparisons use equivalent
scratch datasets and the same row count/constraints. Mixed-load measurements need
bounded concurrent clients and observed throughput/latency; the sequential paced
`push` command is a functional simulator, not a saturation benchmark.
