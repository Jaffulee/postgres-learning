# Example scripts and how to read them

[Course index](../course/INDEX.md) | [Answer sheet](answers.md)

Run commands from the repository root using the Python environment from
[setup](../course/00-setup/README.md). Python examples use `DATABASE_URL` from
your environment or `.env`; they need a running, initialized lab database.
Except for the crash drill, they do not need HTTP services. Read the linked file
before running it, then compare its labelled output with the explanation below.
These are synthetic demonstrations; repeated runs generally retain earlier data.

## Python demonstrations

| Script and command | What it does | Expected evidence and rerun behaviour |
| --- | --- | --- |
| [safe_sql.py](../examples/safe_sql.py): `python examples/safe_sql.py` | Inserts an entity ID containing an apostrophe and SQL-looking text, retries the same event, then selects the entity with a bound value and an allowlisted table identifier. | First tuple is `(event_id, True)`, second is `(same_id, False)`, followed by one matching entity. The text remains data. Each run creates a new event and outbox row. Read `select_entity` for the allowlist. |
| [ingestion.py](../examples/ingestion.py): `python examples/ingestion.py` | Sends version 2 directly to `ingest`, repeats it, accepts late version 1, rejects changed content under the same key, then raises an exception inside an outer transaction after inserting version 3. | `new` and `late` report `True`; `duplicate` reports `False` with the original ID; `conflict` prints an error; `counts (2, 2)` and `version (2,)` show rollback and ordering. Each run uses a new entity. No HTTP is sent. |
| [transaction_retry.py](../examples/transaction_retry.py): `python examples/transaction_retry.py` | Uses two connections and a separate `retry_accounts` table. The competitor increments after the first SERIALIZABLE read; the failed transaction rolls back and the complete callback runs again. | A rolled-back `40001` attempt followed by `final balance: 2; competing increment preserved`. A unique scratch row is retained per run. `retry_transaction` limits attempts and requires an idle autocommit connection. |
| [receiver_projection.py](../examples/receiver_projection.py): `python examples/receiver_projection.py` | Creates separate `receiver_audit` and `receiver_state` tables. Receives version 2, late version 1, an identical retry and a changed-content retry; audit and projection changes share a transaction. | `conflicting replay rejected`, then `audit rows: 2; current version: 2`. Each run retains a new synthetic entity. This is a direct SQL demonstration, not a replacement HTTP server. |
| [crash_after_send.py](../examples/crash_after_send.py): `python examples/crash_after_send.py` | Claims one due outbox row, commits its lease, POSTs to the receiver, then exits without acknowledging delivery. | JSON includes the IDs, `receipt_committed: true` and `acknowledged: false`. With no claimable work it prints a message and exits. It may claim any due row: follow the [isolated scratch drill](../course/05-delivery/README.md) with all workers stopped and the normal receiver running. After lease expiry, a worker retries using the same delivery key. |

## SQL labs

Run each file with `live-lab sql PATH`, for example
`live-lab sql sql/read_events.sql`. The CLI prints each result set as tuples in
statement order; it does not label every column. Open the linked SELECT statements
to identify the columns. Use psql for interactive transactions and COPY input,
and run VACUUM separately outside `BEGIN`.

| File | What it does | What to look for |
| --- | --- | --- |
| [001_schema.sql](../sql/001_schema.sql), via `live-lab init` | Creates missing baseline schema, tables and indexes; preserves existing rows. | Normally no output. Events are immutable history, current_state is the latest version, outbox holds delivery work, receipts deduplicates at the receiver. |
| [read_events.sql](../sql/read_events.sql) | Reads up to 20 events for the newest simulator entity, then up to 20 current-state rows. | History can contain several versions; state holds one per source/entity. No simulator data means the first query is empty. The second query is an unordered sample. |
| [verify_pipeline.sql](../sql/verify_pipeline.sql) | Counts events, outbox, delivered rows and receipts for the newest simulator run. | With services running and delivery drained, a ten-event run gives `(scope, run_id, 10, 10, 10, 10)`. Stop other simulators during verification. No simulator run means no row. |
| [diagnostics.sql](../sql/diagnostics.sql) | Reads queue status, claimable work and age, leases, sessions/blockers, table statistics and sizes. | Six result groups in that order. Due work excludes future retries and active leases; `due=0` does not mean all rows delivered. Tuple estimates may lag; use verification for exact run counts. |
| [index_optimization.sql](../sql/index_optimization.sql) | Creates 100,000 temporary events, analyzes them, compares the latest-50 query before/after a three-column B-tree, then prints index size and results. | 100 matching rows and 50 results; compare scanning and sorting in the labelled plans. All objects disappear when the connection closes. Reruns start fresh without changing pipeline data. |
| [benchmark.sql](../sql/benchmark.sql) | Analyzes generated measurements, compares feed plans, adds persistent B-tree/BRIN indexes and plans a timestamp-range count. | Requires `course.measurements`, created by `live-lab generate`; 100,000 rows supports the optional pagination lab. Timings/plans vary. Indexes remain after the run, so a rerun is not a fresh before-index baseline. |
| [partition_lab.sql](../sql/partition_lab.sql) | Creates a separate range-partitioned table and October/November 2026 partitions, appends 10,000 October rows and plans an October count. | Look for October pruning in the plan. Reruns append another 10,000 rows; baseline event and outbox tables are unchanged. |

## Follow a command into the application

- [cli.py](../src/live_lab/cli.py) dispatches `live-lab` commands. `push` sends
  paced sequential HTTP requests, repeating selected bodies unchanged. `generate`
  streams measurements through COPY and commits each bounded batch; it creates
  no events or delivery work. Its printed row count is rows added by that run.
- [db.py](../src/live_lab/db.py) loads configuration and opens connections with
  connection, statement and lock timeouts. Environment variables override `.env`.
- [events.py](../src/live_lab/events.py) validates envelopes and writes event,
  projection and outbox within `ingest`'s transaction. Follow the duplicate path's
  stored-content comparison and the projection's greater-version condition.
- [server.py](../src/live_lab/server.py) implements the localhost ingest and
  receiver APIs, maps failures to HTTP responses and injects receiver faults.
  The baseline receiver stores receipts; the projection example adds business state.
- [worker.py](../src/live_lab/worker.py) separates `claim` (commit a lease), the
  HTTP request, and `finish` (acknowledge only the matching lease token). Read these
  functions in that order to see why a retry can repeat an HTTP request.
- [test_pipeline.py](../tests/test_pipeline.py) checks persisted invariants and
  HTTP failure paths; [test_worked_examples.py](../tests/test_worked_examples.py)
  checks retry and receiver demonstrations; [test_validation.py](../tests/test_validation.py)
  checks invalid input without a database. Follow [module 10](../course/10-testing/README.md)
  before running integration tests: their dedicated test database is truncated.
- [check_links.py](../scripts/check_links.py), run as `python scripts/check_links.py`,
  checks relative Markdown file paths without a database. It does not validate
  external URLs or heading fragments; follow answer links to check their targets.

Reading a script does not require executing it. For AWS and capstone exercises,
the baseline provides building blocks, not a deployment or a finished load tester.
