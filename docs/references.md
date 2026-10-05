# References and companion learning

[Index](../course/INDEX.md)

Primary documentation checked 2026-10-05. Use PostgreSQL 18 pages for these labs;
recheck AWS and library guidance when updating deployment versions. The module
reading assignments below were opened and checked against their publishers on
that date. PostgreSQL Exercises is supplementary practice, not official guidance.

## Reading alongside the labs

Read the **required** selections before the relevant exercise, then return to the
lab. You do not need to read entire manuals. Times below are planning estimates
for reading only, not measured completion times; allow longer if SQL is new.
Optional reading and practice are extensions, not course acceptance criteria.

| Module | Required selection and purpose | Optional extension | Reading estimate |
| --- | --- | --- | --- |
| [00 Setup](../course/00-setup/README.md) | [Psycopg installation](https://www.psycopg.org/psycopg3/docs/basic/install.html): “Binary installation”; understand why the lock installs a bundled driver. | [SQL tutorial](https://www.postgresql.org/docs/18/tutorial-sql.html), sections 2.3–2.7, if tables, SELECT, joins or aggregates are unfamiliar. | 5–10 min; beginner tutorial 45–90 min |
| [01 Modelling](../course/01-model/README.md) | [Constraints](https://www.postgresql.org/docs/18/ddl-constraints.html), sections 5.5.1–5.5.5; [JSON types](https://www.postgresql.org/docs/18/datatype-json.html), introduction and 8.14.1. Explain what belongs in typed columns and what the database rejects. | SQL basics practice below. | 20–30 min |
| [02 Safe SQL](../course/02-safe-sql/README.md) | [Passing parameters](https://www.psycopg.org/psycopg3/docs/basic/params.html), “execute() arguments” and “SQL injection”; [SQL composition](https://www.psycopg.org/psycopg3/docs/api/sql.html), introduction and `Identifier`. Distinguish values from identifiers. | Review the composition examples against the repository's safe SQL example. | 15–25 min |
| [03 Atomic ingestion](../course/03-ingestion/README.md) | [Psycopg transactions](https://www.psycopg.org/psycopg3/docs/basic/transactions.html), “Transaction contexts”; [INSERT](https://www.postgresql.org/docs/18/sql-insert.html), “ON CONFLICT Clause”. Identify the commit boundary for history, projection and outbox. | Revisit unique constraints from module 01. | 15–25 min |
| [04 Concurrency](../course/04-concurrency/README.md) | [Transaction isolation](https://www.postgresql.org/docs/18/transaction-iso.html), 13.2.1 “Read Committed”; [Explicit locking](https://www.postgresql.org/docs/18/explicit-locking.html), 13.3.2 “Row-Level Locks” and 13.3.4 “Deadlocks”. Predict blocking before running two sessions. | Isolation sections 13.2.2–13.2.3 for Repeatable Read and Serializable. | 20–30 min |
| [05 Delivery](../course/05-delivery/README.md) | [SELECT](https://www.postgresql.org/docs/18/sql-select.html), “The Locking Clause”, including the `SKIP LOCKED` caveat; [pipeline guarantees](architecture.md). Explain why a queue lease cannot make HTTP effects exactly once. | Compare the optional receiver projection example with the guarantees. | 10–20 min |
| [06 Scale](../course/06-scale/README.md) | [Psycopg COPY](https://www.psycopg.org/psycopg3/docs/basic/copy.html), “Writing data row-by-row”; [PostgreSQL COPY](https://www.postgresql.org/docs/18/sql-copy.html), description and `STDIN`. Understand client streaming versus server file access. | COPY format and error-handling options; keep large runs opt-in. | 10–20 min |
| [07 Reads](../course/07-reads/README.md) | [Using EXPLAIN](https://www.postgresql.org/docs/18/using-explain.html), 14.1.1–14.1.2; [Multicolumn indexes](https://www.postgresql.org/docs/18/indexes-multicolumn.html), B-tree leading-column discussion; [Indexes and ORDER BY](https://www.postgresql.org/docs/18/indexes-ordering.html). Explain filtering, ordering and LIMIT work before/after the index. | [Index types](https://www.postgresql.org/docs/18/indexes-types.html), BRIN; joins and aggregates practice below. | 25–40 min |
| [08 Retention](../course/08-retention/README.md) | [Partitioning](https://www.postgresql.org/docs/18/ddl-partitioning.html), 5.12.2.1 “Example”, 5.12.2.2 “Partition Maintenance”, 5.12.2.3 “Limitations” and 5.12.4 “Partition Pruning”. Explain the unique-key restriction and retention boundary. | Partitioning best practices, section 5.12.6. | 20–30 min |
| [09 Operations](../course/09-operations/README.md) | [Routine vacuuming](https://www.postgresql.org/docs/18/routine-vacuuming.html), 24.1.1–24.1.3; [Statistics](https://www.postgresql.org/docs/18/monitoring-stats.html), “pg_stat_activity”; [SQL dump](https://www.postgresql.org/docs/18/backup-dump.html), 25.1.1 “Restoring the Dump”. Distinguish maintenance, diagnosis and recovery. | Remaining backup formats and `pg_stat_all_tables` statistics. | 25–40 min |
| [10 Testing](../course/10-testing/README.md) | [pytest assertions](https://docs.pytest.org/en/stable/how-to/assert.html), “Asserting with the assert statement” and “Assertions about expected exceptions”; [fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html), “Teardown/Cleanup”. Connect each assertion to a pipeline invariant. | Fixtures: “Safe teardowns”; inspect the dedicated-database fixtures locally. | 15–25 min |
| [11 RDS/Lambda, optional](../course/11-rds-lambda/README.md) | [RDS TLS](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/PostgreSQL.Concepts.General.SSL.html), “Requiring an SSL connection to a PostgreSQL DB instance” and “Connecting to a PostgreSQL DB instance over SSL”; [Lambda with RDS](https://docs.aws.amazon.com/lambda/latest/dg/services-rds.html), “Configuring your function to work with RDS resources”; [RDS release calendar](https://docs.aws.amazon.com/AmazonRDS/latest/PostgreSQLReleaseNotes/postgresql-release-calendar.html). Read before selecting a version or connection policy. | [RDS Proxy](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy.html), concepts and limitations; a reading assignment does not require provisioning. | 20–35 min |
| [12 Capstone](../course/12-capstone/README.md) | Revisit [pipeline guarantees](architecture.md), the [runbook](runbook.md), and [SQL dump](https://www.postgresql.org/docs/18/backup-dump.html) sections 25.1–25.1.1. Use them to explain your report's commit, retry and recovery boundaries. | Module 11 sources only for the AWS extension. | 15–25 min |

## Free supplementary SQL practice

These use a separate synthetic club dataset in the site's browser exercises;
do not load it into the pipeline database. Attempt a query before showing its
answer, and explain why the result matches the question.

- Before module 01: [Basic queries](https://pgexercises.com/questions/basic/),
  especially “Retrieve everything from a table”, “Control which rows are
  retrieved” and “Working with dates” (estimated 20–40 min).
- Alongside module 01: use that same basic-query set to practise choosing columns
  and filtering typed values. It supplements SQL fluency; use the official
  constraints reading for schema design.
- Alongside module 07: [Joins and subqueries](https://pgexercises.com/questions/joins/),
  first the join introduction and then “Produce a list of all members, along with
  their recommender”; [Aggregation](https://pgexercises.com/questions/aggregates/),
  “Count the number of facilities” and “Count the number of members who have made
  at least one booking” (estimated 30–60 min). These practise query semantics;
  the local EXPLAIN lab supplies the plan and index experiments.

## Documentation version checks

The Psycopg links are rolling documentation: on 2026-10-05 their heading showed
`3.3.7.dev1`, while this repository's lock pins `psycopg` and `psycopg-binary`
to `3.3.6`. Follow the APIs demonstrated in this course; do not assume a feature
marked new in a later release works in the pinned environment. Compare your
installed version with [requirements](requirements.md) before copying examples.

## Reference lookup

| Topic | Documentation |
| --- | --- |
| Basics | [PostgreSQL tutorial](https://www.postgresql.org/docs/18/tutorial.html) |
| Integrity | [Constraints](https://www.postgresql.org/docs/18/ddl-constraints.html) |
| Payloads | [JSON types](https://www.postgresql.org/docs/18/datatype-json.html) |
| HTTP JSON validation | [Python JSON decoding and non-finite numbers](https://docs.python.org/3/library/json.html) |
| Isolation | [Concurrency control](https://www.postgresql.org/docs/18/mvcc.html) |
| Locks | [Explicit locking](https://www.postgresql.org/docs/18/explicit-locking.html) |
| Load | [COPY](https://www.postgresql.org/docs/18/sql-copy.html) |
| Plans | [EXPLAIN](https://www.postgresql.org/docs/18/using-explain.html) |
| Indexes | [Indexes](https://www.postgresql.org/docs/18/indexes.html), [BRIN](https://www.postgresql.org/docs/18/brin.html) |
| Retention | [Partitioning](https://www.postgresql.org/docs/18/ddl-partitioning.html) |
| Maintenance | [Vacuuming](https://www.postgresql.org/docs/18/routine-vacuuming.html) |
| Observability | [Monitoring](https://www.postgresql.org/docs/18/monitoring-stats.html) |
| SQL values | [Psycopg parameters](https://www.psycopg.org/psycopg3/docs/basic/params.html) |
| SQL identifiers | [SQL composition](https://www.psycopg.org/psycopg3/docs/api/sql.html) |
| Transactions | [Psycopg transactions](https://www.psycopg.org/psycopg3/docs/basic/transactions.html) |
| Driver setup | [Psycopg installation](https://www.psycopg.org/psycopg3/docs/basic/install.html) |
| Tests | [pytest](https://docs.pytest.org/en/stable/) |
| RDS | [PostgreSQL guide](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_PostgreSQL.html) |
| Versions | [RDS release calendar](https://docs.aws.amazon.com/AmazonRDS/latest/PostgreSQLReleaseNotes/postgresql-release-calendar.html) |
| TLS | [RDS SSL](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/PostgreSQL.Concepts.General.SSL.html) |
| Metrics | [Database Insights](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_DatabaseInsights.html) |
| Lambda | [Lambda with RDS](https://docs.aws.amazon.com/lambda/latest/dg/services-rds.html) |
| Connections | [RDS Proxy](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-proxy.html) |
| Recovery | [Point-in-time restore](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_PIT.html) |

Use [PostgreSQL Exercises](https://pgexercises.com/) for free supplementary SQL
practice alongside modules 1 and 7. The official PostgreSQL tutorial is the primary
introductory course; neither replaces this repository's pipeline failure labs.
