# 12 - Capstone: prove the pipeline under live load

[Previous: local tests](../10-testing/README.md) | [Optional AWS module](../11-rds-lambda/README.md) | [Index](../INDEX.md)

Prerequisites: modules 00–10. Complete this capstone locally; RDS and an inherited
Lambda application are optional extensions. This is a learner-built project:
allow several sessions to implement measurements and recovery evidence beyond
the guided labs. Predict the bottleneck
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

Extend the baseline with a real application projection on the receiver side, including
version guards and a payload contract. Decide equal-version policy and make it a test.
Implement retryable SQLSTATE handling without replaying external HTTP inside a retried
transaction. Add bounded concurrent load generation and percentile measurements.

For receiver and retry starting points, use the optional worked examples in
[delivery](../05-delivery/README.md) and [concurrency](../04-concurrency/README.md).
Adapt them and explain the choices; merely running them is not a completed capstone.

Optional AWS/takeover extension: after [module 11](../11-rds-lambda/README.md),
repeat selected tests in an authorised RDS sandbox and record TLS/roles, connection
budget, network overhead and restore evidence. If you have inherited Lambdas,
also produce a SQL inventory, one safe refactor, a multi-database reconciliation
plan and staged rollback procedure. A learner without an existing application
can skip the takeover work entirely.

Break one assumption intentionally and show the corrected design. Completion means
someone else can reproduce the report from commands and evidence, and explain where
atomicity ends. Do not claim production readiness solely because the demo passes.

Read [references](../../docs/references.md) and use the
[evidence template](../../docs/evidence-template.md). Submit results as a local
Markdown report in `artifacts/` or a sanitised committed report of your choosing.

## Questions and expected answers

Start from [ingestion.py](../../examples/ingestion.py),
[transaction_retry.py](../../examples/transaction_retry.py),
[receiver_projection.py](../../examples/receiver_projection.py) and the isolated
[crash drill](../05-delivery/README.md). Use
[verify_pipeline.sql](../../sql/verify_pipeline.sql) for exact simulator-run counts
and [diagnostics.sql](../../sql/diagnostics.sql) for queue/session evidence. The
[script guide](../../docs/script-guide.md) explains their scope and side effects;
the [answer sheet](../../docs/answers.md) collects reasoning checkpoints.

**Question:** What is the expected bottleneck and acceptable latency?

**Expected answer:** There is no fixed answer. State a prediction, define a latency
objective and measure throughput, read percentiles, errors, queue age and resource
use under a documented workload. If push traffic is paced below capacity, its rate
limit may dominate the result. Compare equivalent datasets and change one variable
at a time; use observed evidence to revise the prediction. Bundled demonstrations
do not already supply the capstone's concurrent load/percentile measurements.

**Question:** What evidence proves ordering and duplicate effects are handled?

**Expected answer:** Deliver a newer version before an older one and verify both
audit entries but unchanged latest state. Repeat an event and demonstrate one
business effect committed with its receipt. Reject changed content under a reused
identity and test the chosen equal-version policy. A repeated HTTP request is
allowed; claiming exactly-once HTTP effects is not. The baseline receipt count
alone does not prove correctness of a business projection you have yet to build.

**Question:** Where does atomicity end, and what makes the recovery report reproducible?

**Expected answer:** Event, projection and outbox can commit together locally;
HTTP and another database are separate boundaries. Document the crash point,
pending intent, preserved identity, lease reclaim, remote deduplication and final
state. Provide exact commands, versions, dataset/limits, observed outputs and a
restore/replay runbook someone else can follow. Mark unrun AWS or optional tests
honestly. A successful demo is evidence for its tested scope, not production readiness.
