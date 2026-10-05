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

Break: abort a COPY batch midway in a scratch session. Expect earlier batches retained
and the current batch rolled back. Explain restart keys/checkpoints for a real import.
Complete the core lab with an evidence table comparing the two 10k batch runs and
an explanation of batch rollback. Add volume/read-pressure evidence only for the
optional extensions you attempt.
Read [COPY](https://www.postgresql.org/docs/18/sql-copy.html).
