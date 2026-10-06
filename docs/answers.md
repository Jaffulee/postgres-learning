# Course answer sheet

[Course index](../course/INDEX.md) | [Script guide](script-guide.md)

Each module contains a **Questions and expected answers** section. Use the links
below to check your reasoning beside the commands it explains. Try the question
first, then compare your answer. Equivalent wording is fine.

These are model answers, not observed results from your machine. Record actual
counts, errors and plans in your [evidence notes](evidence-template.md). Timings,
chosen query plans, capacity budgets and capstone bottlenecks need measurement;
there is no fixed performance answer to copy.

| Module | Answer checkpoints |
| --- | --- |
| [00 Setup](../course/00-setup/README.md#questions-and-expected-answers) | Processes, persistence, duplicate counts and reconnect |
| [01 Model](../course/01-model/README.md#questions-and-expected-answers) | History/state, typed fields, timestamps and constraints |
| [02 Safe SQL](../course/02-safe-sql/README.md#questions-and-expected-answers) | Bound values, identifiers, allowlists and empty lists |
| [03 Ingestion](../course/03-ingestion/README.md#questions-and-expected-answers) | Identical/conflicting retries, late/equal versions and rollback |
| [04 Concurrency](../course/04-concurrency/README.md#questions-and-expected-answers) | Blocking, snapshots, stale writes, deadlocks and full retries |
| [05 Delivery](../course/05-delivery/README.md#questions-and-expected-answers) | Crash ambiguity, claims, leases, exhaustion and ordering |
| [06 Scale](../course/06-scale/README.md#questions-and-expected-answers) | COPY batches, rollback, checkpoints and benchmark limits |
| [07 Reads](../course/07-reads/README.md#questions-and-expected-answers) | Feed indexes, costs, cursors, BRIN and JSON fields |
| [08 Retention](../course/08-retention/README.md#questions-and-expected-answers) | Pruning, partition schedule, dedup horizon and detach |
| [09 Operations](../course/09-operations/README.md#questions-and-expected-answers) | Maintenance, vacuum, backlog and restore evidence |
| [10 Tests](../course/10-testing/README.md#questions-and-expected-answers) | Ambiguous HTTP, regression tests and honest failure matrices |
| [11 RDS/Lambda](../course/11-rds-lambda/README.md#questions-and-expected-answers) | TLS, privileges, connection budget, commit and multiple databases |
| [12 Capstone](../course/12-capstone/README.md#questions-and-expected-answers) | Measured bottlenecks, receiver effects and reproducible recovery |

For open design exercises, a good answer states the chosen policy, why it fits
the workload, what can fail, and how a test detects that failure. The baseline's
first-arrival equal-version policy is a teaching choice, not a universal rule.

Official guidance checked **2026-10-06**: [INSERT / ON CONFLICT](https://www.postgresql.org/docs/18/sql-insert.html),
[transaction isolation](https://www.postgresql.org/docs/18/transaction-iso.html),
[Psycopg parameters](https://www.psycopg.org/psycopg3/docs/basic/params.html),
and [partitioning](https://www.postgresql.org/docs/18/ddl-partitioning.html).
Also checked [multicolumn indexes](https://www.postgresql.org/docs/18/indexes-multicolumn.html),
[vacuum](https://www.postgresql.org/docs/18/routine-vacuuming.html),
[RDS TLS](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/PostgreSQL.Concepts.General.SSL.html)
and [Lambda/RDS connections](https://docs.aws.amazon.com/lambda/latest/dg/services-rds.html).
Script behaviour and example outputs were checked against this repository's code.
