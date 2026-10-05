# Course implementation plan

[Navigation index](INDEX.md)

## Outcome

Build and explain a live event pipeline: HTTP push -> PostgreSQL event history +
current projection + transactional outbox -> worker -> receiving application.
Use synthetic order-status events to retain the original draft's OLTP context.
PostgreSQL owns integrity and atomicity; Python makes experiments observable.

## Sequence and deliverables

00. Setup: reproducible local PostgreSQL, Python requirements and configuration.
01. Model: typed identifiers/timestamps plus JSONB payload and constraints.
02. Safe SQL: value binding, identifier composition and inherited Lambda refactoring.
03. Ingest: duplicates, conflicting replays, late events, atomic projection/outbox.
04. Concurrency: two-session MVCC, blocking, deadlocks and transaction retries.
05. Deliver: leased outbox, multiple workers, backoff, poison messages and replay.
06. Scale: bounded COPY generator, rates, batch sizes, mixed workload measurements.
07. Read: B-tree/BRIN, EXPLAIN BUFFERS, keyset pagination and index write costs.
08. Retain: range partitions, pruning, missing partitions and deduplication lifetime.
09. Operate: VACUUM, statistics, queue lag, incidents and backup/restore rehearsal.
10. Test: integration assertions, HTTP fault injection, crash/recovery matrix.
11. RDS/Lambda: versions, TLS, roles, connections, SQL inventory and multi-DB recovery.
12. Capstone: measured ingestion + reads + delivery, failure recovery and runbook.

## Implementation approach

Provide a small runnable baseline, then deliberately isolate performance and
partition experiments from the delivery tables. Do not enqueue a million outbound
calls merely to learn storage. Module SQL and learner changes extend the baseline.
Use a standard-library HTTP server to minimise required frameworks; Psycopg 3 is
the database driver. pytest checks invariants against a dedicated test database.

## Review and validation

Have independent subagents check this plan and the resulting implementation.
Check Markdown links, Python syntax, CLI help, dependency installation, unit tests,
and integration tests on PostgreSQL 18. Record environment blockers explicitly.
Keep exact installed dependency versions in a lock file after resolution; document
how to refresh them. Cloud provisioning remains a learner exercise.

## Completion definition

README and index reach every module; setup commands match actual files; simulator,
ingestion, worker, data generator and diagnostics run; failure semantics are honest;
requirements list required and optional software; official reference links cover
PostgreSQL, Psycopg and RDS. Each lab produces evidence a learner can assess.
