# 12 - Capstone: prove the pipeline under live load

[Previous](../11-rds-lambda/README.md) | [Index](../INDEX.md)

Prerequisites: modules 01-10; RDS is optional for the first run. Predict the bottleneck
before measuring. Use synthetic data only, with a documented rate and payload size.

Produce a reproducible report containing:

1. Schema and transaction diagram; immutable history, current state and outbox rules.
2. 10k/100k/optional 1m-row storage comparison, COPY batch choices and index cost.
3. Sustained pushes + concurrent bounded reads + competing workers. Record throughput,
   errors, read p50/p95/p99, queue age and database size; define your own latency SLO.
4. Duplicate, conflicting, late and malformed pushes; demonstrate invariants with SQL.
5. Receiver 500/timeout, worker crash after send and stale lease completion. Explain
   receiver idempotency and prove replay does not double-apply an effect.
6. Partition/retention proposal based on query access patterns and dedup lifetime.
7. A tested debugging runbook and backup/restore rehearsal.
8. For your inherited Lambdas: SQL inventory, one safe refactor, connection budget,
   multi-database reconciliation plan and staged rollback procedure.

Extend the baseline with a real application projection on the receiver side, including
version guards and a payload contract. Decide equal-version policy and make it a test.
Implement retryable SQLSTATE handling without replaying external HTTP inside a retried
transaction. Add bounded concurrent load generation and percentile measurements.

Break one assumption intentionally and show the corrected design. Completion means
someone else can reproduce the report from commands and evidence, and explain where
atomicity ends. Do not claim production readiness solely because the demo passes.

Read [references](../../docs/references.md) and use the
[evidence template](../../docs/evidence-template.md). Submit results as a local
Markdown report in `artifacts/` or a sanitised committed report of your choosing.
