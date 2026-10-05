# References and companion learning

[Index](../course/INDEX.md)

Primary documentation checked 2026-10-05. Use PostgreSQL 18 pages for these labs;
recheck AWS and library guidance when updating deployment versions.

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
