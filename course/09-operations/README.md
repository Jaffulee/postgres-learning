# 09 - Observe database health and backlog

[Previous](../08-retention/README.md) | [Index](../INDEX.md) | [Next](../10-testing/README.md)

Prerequisites: measurements and outbox. Predict why an append-only log still needs
maintenance while a repeatedly updated queue creates dead tuples.

```powershell
live-lab sql sql/diagnostics.sql
```

Record table sizes, approximate live/dead tuple counts, last autovacuum/analyze,
waiting sessions, transaction age and oldest due work. Stats are estimates and may
lag. Restrict production diagnostic roles; full session visibility needs privileges.

In psql, outside BEGIN, run each command separately:

```sql
ANALYZE course.measurements;
VACUUM (VERBOSE,ANALYZE) course.measurements;
```

Optional old-snapshot extension: update the same scratch rows many times while another session
holds an old REPEATABLE READ snapshot that has read them. Observe dead tuples and
vacuum limitations. Release that snapshot, rerun vacuum and compare. Explain why
normal vacuum makes space reusable but does not necessarily shrink the file.
Do not substitute VACUUM FULL casually: it rewrites the table and takes strong locks.

Investigate per-table autovacuum scale factors for a huge append log and a small,
high-churn outbox. Include freeze age, statistics freshness, visibility-map effects
and transaction age; never disable autovacuum to improve a benchmark.
Optional: configure pg_stat_statements locally via shared_preload_libraries and
CREATE EXTENSION; on RDS use a compatible parameter group and planned restart.

Backup rehearsal: stop producers/workers for a stable comparison, then use container
tools to avoid Windows binary redirection issues. Choose a new, unused restore DB:

```powershell
docker compose exec postgres pg_dump -U learner -d live_lab -Fc -f /tmp/live_lab.dump
docker compose exec postgres createdb -U learner live_lab_restored
docker compose exec postgres pg_restore -U learner -d live_lab_restored --no-owner /tmp/live_lab.dump
docker compose exec postgres psql -U learner -d live_lab_restored -c 'SELECT count(*) FROM course.events; SELECT count(*) FROM course.outbox;'
```

Compare counts to the stopped source and inspect current-state/outbox FK integrity.
The dump is in the container filesystem; copy it out with `docker compose cp
postgres:/tmp/live_lab.dump artifacts/live_lab.dump` if you need it after container
removal. A database dump is distinct from cluster globals/roles and RDS PITR.
Run a second restore into another new DB rather than overwriting one accidentally.

Complete with a backlog incident report, verified restore and maintenance recommendation supported
by measurements. Read [vacuum](https://www.postgresql.org/docs/18/routine-vacuuming.html)
and [monitoring](https://www.postgresql.org/docs/18/monitoring-stats.html).
