# Validation record

[Index](../course/INDEX.md)

Validation date: 2026-10-05. Python 3.14 on Windows; dependency versions in
`requirements.lock.txt`. No AWS resources or external application APIs are touched.

- Independent plan review checked learning outcomes, live-data failure semantics,
  partition uniqueness and RDS connection requirements.
- Independent implementation review checked SQL/transactions and lease fencing.
  Fixes include unique simulator entities per run, version metadata in deliveries,
  HTTP status diagnostics, stale completion logging and a stable BRIN cutoff.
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
