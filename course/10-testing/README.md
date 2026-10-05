# 10 - Test invariants and debug failure paths

[Previous](../09-operations/README.md) | [Index](../INDEX.md) | [Next: local capstone](../12-capstone/README.md) | [Optional: AWS](../11-rds-lambda/README.md)

Prerequisite: modules 03-05. Predict what makes a test meaningful when a network
success may be ambiguous. Run `python -m pytest -m "not integration"` for unit-only
checks. Without TEST_DATABASE_URL, a full run skips database tests; the quick start's
`.env` sets that variable, so create the dedicated database before a full run.

Create a **dedicated** local test database once:

```powershell
docker compose exec postgres createdb -U learner live_lab_test
```

Copy `.env.example` to `.env` if not already done, then `python -m pytest`.
Integration tests truncate the four course tables in that test database. They require
a database name ending `_test` and reject the main database. Never point them at RDS
production. Concurrent test runs against the same test database are unsupported.

Test duplicate keys, conflicting content, rollback, stale events, concurrent same-key
ingestion, distinct worker claims and lease fencing. Read tests before executing.
The tests assert database invariants, not incidental implementation structure.
Automated HTTP checks also cover malformed JSON, a stalled partial body, injected
500 responses and a receipt committed after the sender times out.
The [CI workflow](../../.github/workflows/checks.yml) runs these checks on Python
3.12 and 3.14 with a disposable PostgreSQL 18 service. Each job creates its own
test database; CI never connects to your local database or AWS.

| Failure | Evidence to capture | Expected invariant |
| --- | --- | --- |
| invalid push | HTTP 400, counts | no partial rows |
| stopped database | HTTP failure | no claimed durable success |
| duplicate push | returned ID | one event/outbox |
| receiver 500 | attempt/status | bounded backoff and dead row |
| receiver timeout | receipt + attempt | possible duplicate transport, one receipt |
| worker crash after send | expired lease | reclaim and deduplicate |
| deadlock | SQLSTATE 40P01 | rollback + bounded full retry |
| connection flood | DB sessions | capacity limit, recoverable failure |

Crash and connection-flood drills remain optional learner experiments. For the core
failure matrix, record automated test evidence for the invariants it covers plus
observations from earlier core labs. Mark unattempted optional drills "not run";
do not invent observed results. A regression test may extend an identified lab bug
rather than requiring access to an inherited application.
Add application contract tests before refactoring real Lambda SQL. Avoid snapshot
tests of entire query strings; assert rows, permissions, rollback and error mapping.
Complete with a failure matrix containing observed results and one regression test
for an existing pipeline bug. Read [pytest](https://docs.pytest.org/en/stable/).
