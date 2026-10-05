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
- Initial test run: 8 unit tests passed; 5 integration tests skipped before DB setup.
- PostgreSQL integration and smoke validation are in progress; update this record
  with final evidence before declaring them passed.

RDS networking/TLS, real Lambda packaging, cloud restore and large-scale saturation
tests require a learner's authorised sandbox and are not validated by local tests.
