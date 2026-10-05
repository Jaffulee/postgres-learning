# Validation record

[Index](../course/INDEX.md)

Validation date: 2026-10-05. Python 3.14 on Windows; dependency versions in
`requirements.lock.txt`. No AWS resources or external application APIs are touched.

- Independent plan review checked learning outcomes, live-data failure semantics,
  partition uniqueness and RDS connection requirements.
- Independent implementation review checked SQL/transactions and lease fencing.
  Fixes include unique simulator entities per run, version metadata in deliveries,
  HTTP status diagnostics and stale completion logging.
- Independent course review checked links and runnable instructions. Fixes include
  repeatable safe-SQL examples, separate unit-only commands, pagination data volume
  and a concrete backup/restore exercise.
- Dependencies installed successfully; CLI help and Python compilation passed.
- PostgreSQL 18.6 (official Docker image) integration run: 14 tests passed,
  including eight unit checks and six database/HTTP integration checks.
- Init, atomic ingestion/rollback example and safe SQL example executed successfully.
- COPY generated 10,000 rows in bounded batches; query plans showed a changed access
  path after B-tree creation and October-only partition access. This smoke result
  is not a portable performance guarantee or a large-scale benchmark.
- Diagnostics, standalone VACUUM and custom-format pg_dump/pg_restore succeeded;
  the restored database had the same three events and three outbox rows as source.
- Relative Markdown links resolve; Python compilation and dependency checks pass.
- Final review added PostgreSQL JSONB comparisons for type-sensitive duplicate
  content (numeric 1 versus boolean true), covered on ingress and receiver paths.

Local artifacts: `.venv` contains installed dependencies. Validation created Compose
storage with `live_lab`, `live_lab_test` and `live_lab_restored`, all synthetic.
The database is stopped after validation with its volume retained; use the quick
start to restart it. No persistent API/worker processes are left running.

RDS networking/TLS, real Lambda packaging, cloud restore and large-scale saturation
tests require a learner's authorised sandbox and are not validated by local tests.

## Review validation, 2026-10-05

The follow-up [assessment](review.md) corrected the benchmark cutoff and hardened
the HTTP contract. The final suite passed **22 tests**: 14 unit checks and eight
PostgreSQL/HTTP integration checks, with no skips. Integration fixtures operated
only on `live_lab_test`. New checks cover invalid JSON values/encoding/nesting,
partial-body inactivity timeout, HTTP 500 and ambiguous timeout completion.
Independent reviewers checked the changes; the implementation reviewer also ran
the 14 unit checks separately.

Executed every repository script against a new `review_20261005_smoke` database:

- CLI `init` twice (preserved existing objects), both `serve` modes, `push`,
  `worker --once`, `generate` (10,000 rows, 1,000-row batches) and `sql`.
- All three examples: ingestion, safe SQL and crash after send.
- All five SQL files: schema, benchmark, read events, partitions and diagnostics.
- Markdown link checker; Python compilation of source/examples/scripts; pip check
  and CLI help also passed.

The pipeline smoke run ended with six events, six delivered outbox rows and six
receipts. The crash example committed a receipt without acknowledging; expiring
its scratch lease then reclaiming it retained one receipt for that delivery key.
Standalone VACUUM succeeded. This is bounded execution coverage, not exhaustive
verification of every interactive failure exercise or a performance benchmark.
Backup/restore results above are from the earlier validation and were not rerun
for these changes. Native PostgreSQL commands and RDS/Lambda were not executed.

The scratch database is retained with synthetic data. API processes were stopped
by the harness. The Compose database is stopped after review with its volume
retained; no learner database was reset. An ignored local harness remains in
`artifacts/review_smoke.py` as execution evidence, not a repeatable test fixture.

## Continuous integration added, 2026-10-05

The CI workflow provisions a disposable PostgreSQL 18 service for each Python
3.12/3.14 job and runs the full suite, navigation, compilation, dependency and CLI
checks. Configuration was checked against
[GitHub's PostgreSQL service guide](https://docs.github.com/en/actions/tutorials/use-containerized-services/create-postgresql-service-containers)
and the official [checkout](https://github.com/actions/checkout) and
[setup-python](https://github.com/actions/setup-python) guidance on this date.
Local equivalent checks pass on Windows/Python 3.14. The GitHub-hosted workflow
has not been executed yet; Python 3.12/Linux validation awaits its first run.

## Worked solutions added, 2026-10-05

Executed `examples/transaction_retry.py` and `examples/receiver_projection.py`
against the synthetic scratch database. The first forced a real serialization
conflict and finished at balance 2 after retry; the second retained two audit rows
and current version 2 after late/duplicate/conflicting arrivals. New database tests
cover retry exhaustion, nonretryable errors, atomic receiver rollback and concurrent
receiver versions and the equal-version first-wins policy. The full suite now
passes **30 tests** with no skips. Links,
Python compilation, dependency checks and whitespace checks pass. Independent
review covered the CI configuration and worked-solution implementation.
