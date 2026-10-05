# Course index

[Repository home](../README.md) | [Plan](PLAN.md) | [References](../docs/references.md)

Start at 00; modules 01-10 use only local PostgreSQL. Module 11 moves the same
SQL/application concepts to RDS and existing Python Lambdas. Budget roughly 2-4
hours per module, more for the capstone. SQL beginners should first complete the
[official tutorial](https://www.postgresql.org/docs/18/tutorial.html).

| Done | Module | Evidence of learning |
| --- | --- | --- |
| [ ] | [00 Setup](00-setup/README.md) | connected engine, CLI and schema |
| [ ] | [01 Modelling](01-model/README.md) | constraints and typed/JSONB tradeoffs |
| [ ] | [02 Safe SQL](02-safe-sql/README.md) | values and identifiers composed safely |
| [ ] | [03 Atomic ingestion](03-ingestion/README.md) | duplicate/late event invariants |
| [ ] | [04 Transactions and concurrency](04-concurrency/README.md) | snapshots, locks, deadlock explanation |
| [ ] | [05 Outbound delivery](05-delivery/README.md) | retry/crash evidence and deduplication |
| [ ] | [06 Append-heavy scale](06-scale/README.md) | measured COPY throughput and mixed load |
| [ ] | [07 Application reads](07-reads/README.md) | plans, index costs, keyset cursors |
| [ ] | [08 Partitioning and retention](08-retention/README.md) | pruning and dedup lifetime design |
| [ ] | [09 Operations](09-operations/README.md) | VACUUM and backlog incident notes |
| [ ] | [10 Testing and debugging](10-testing/README.md) | invariant tests and failure matrix |
| [ ] | [11 RDS and Lambda takeover](11-rds-lambda/README.md) | connection budget and SQL inventory |
| [ ] | [12 Capstone](12-capstone/README.md) | measured pipeline and recovery runbook |

Every lab follows **predict -> run -> observe -> explain -> break -> fix**.
Run commands at repository root in an activated Python environment. SQL files run
with `live-lab sql PATH`; interactive two-session labs run in `psql`. For explicit
transactions, VACUUM, concurrent index operations and session timing, use psql;
the CLI sends a complete file as a single PostgreSQL query message.

Keep predictions and actual results in local `artifacts/` using
[the evidence template](../docs/evidence-template.md). Completing a module means
explaining its invariant and failure, not simply copying commands. Commands that
destroy lab data are explicitly labelled; do not run against production databases.
