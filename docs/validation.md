# Validation record

[Index](../course/INDEX.md)

## Course explanations and answer checkpoints, 2026-10-06

Documentation changes add a [script guide](script-guide.md), an
[answer sheet](answers.md) and 44 question/expected-answer pairs across all 13
modules. An independent reviewer checked scripts, commands, expected counts,
transaction boundaries and learning outcomes. The review corrected a distinction:
a crash without acknowledgment waits for lease expiry; a handled HTTP timeout
clears the lease and schedules retry backoff.

Local validation on Windows/Python 3.14:

- `python -m pytest -ra`: **14 passed, 16 skipped**. `TEST_DATABASE_URL` is not
  configured and the Docker engine is unavailable, so PostgreSQL/HTTP integration
  checks and database-backed script execution were not rerun for this change.
  A pytest cache-write warning occurred during simultaneous reviewer checks;
  assertions passed. Earlier database validation below is historical evidence.
- `python scripts/check_links.py`: relative Markdown file links resolve. The
  reviewer separately checked all 13 answer-section targets because this checker
  does not validate heading fragments.
- `git diff --check`: passed. Source code, SQL and dependencies are unchanged.
- Official INSERT, isolation, parameter binding, partitioning, multicolumn-index,
  vacuum and RDS/Lambda TLS/connection guidance was checked against publisher
  documentation on this date; linked guidance appears in the modules and answers.

Expected answers describe code behaviour, not new runtime observations. No learner
database was reset and no AWS resources were created.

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

## Learner onboarding and indexing, 2026-10-05

Windows/Python 3.14, PostgreSQL 18.6. The full suite passed **30 tests**, with no
skips. Link checks, compilation, dependency checks and whitespace checks passed.
Independent reviewers checked the learner route, commands, verification SQL,
index lab and reading assignments; reported core/optional mismatches were fixed.
New official/supplementary reading links were opened and checked against their
publishers; the reading guide records the verification date and version caveat.

Created `review_onboarding_20261005`, a new synthetic scratch database, without
resetting existing learner data. Execution evidence:

- Started ingestion and receiver on their documented default localhost ports plus
  the continuous worker. Ten unique pushes with five duplicates verified exactly
  ten events/outbox/delivered/receipts; a second one-event run verified `(1,1,1,1)`
  independently of the retained earlier data.
- Executed module 01's invalid INSERTs: `23514`, `23514`, `23502`. Its valid
  transaction returned the expected row and rolled back without retaining it.
- Executed the two-session blocking, REPEATABLE READ and READ COMMITTED sequences;
  reproduced `40P01` and rolled back both sessions without retaining drill writes.
- Executed both 10k COPY batch sizes, the schema and all other SQL files. Repeated
  the new index lab twice: 100,000/100 total/matching rows, sequential scan removing
  99,900 rows before indexing, index scan returning 50 rows without a separate sort
  afterwards. The index was about 3.9 MiB. These observed plans are evidence, not a
  portable latency guarantee. The incomplete entity-only index still needed Sort.
- Confirmed temporary index-lab objects disappear at connection close, the December
  missing-partition failure/fix works, and a failed COPY batch retains two earlier
  committed rows. Standalone VACUUM succeeded. Copied progress/evidence links resolve.
- Executed safe SQL, ingestion, transaction-retry and receiver-projection examples;
  crash-after-send execution is recorded in the earlier validation above.

Ignored harnesses in `artifacts/onboarding_smoke.py` and `artifacts/last_labs_smoke.py`
retain local command evidence. API/worker processes were cleaned up and Compose
was stopped with its volume retained after validation. Bash/native installation,
fresh software installation, cloud deployment and every manual failure drill were
not executed. Database-outage and backup/restore guidance draw on earlier validation;
they were not rerun for this documentation change.
