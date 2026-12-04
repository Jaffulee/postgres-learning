# 00 - Your first observable lab session

[Home](../../README.md) | [Index](../INDEX.md) | [Next: model](../01-model/README.md)

Prerequisites: [required software](../../docs/requirements.md), basic terminal use
and Python/SQL familiarity. Start Docker in Linux container mode. No AWS account
is needed. Allow 30–60 minutes after installing the software; installation may
take longer. Predict which process executes SQL and what survives Python exiting.

## 1. Get the repository and configure it

Open a terminal in a directory where you keep projects. If you already have this
repository, open its root (the directory containing `pyproject.toml`) and skip
`git clone` and the following `cd`. Run the block for your shell. The copy commands preserve
an existing `.env`.

PowerShell:

```powershell
git clone https://github.com/Jaffulee/postgres-learning.git
cd postgres-learning
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.lock.txt
python -m pip install --no-deps -e .
if (-not (Test-Path -LiteralPath .env)) { Copy-Item .env.example .env }
```

macOS/Linux (Bash):

```bash
git clone https://github.com/Jaffulee/postgres-learning.git
cd postgres-learning
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.lock.txt
python -m pip install --no-deps -e .
if [ ! -e .env ]; then cp .env.example .env; fi
```

Before running `init`, check that the effective `DATABASE_URL` points to the
local course database. The example targets `127.0.0.1:5432/live_lab`. An exported
`DATABASE_URL` takes precedence over `.env`. If it points elsewhere, clear the
override in this terminal with `Remove-Item Env:DATABASE_URL` (PowerShell) or
`unset DATABASE_URL` (Bash), then verify that `.env` has the local address above.

```sh
docker compose up -d --wait
live-lab init
```

`init` creates missing objects and preserves rows. It normally exits without
printing anything. Compose creates `live_lab`. The integration tests use a
separate database.

If PowerShell blocks activation, keep system policy unchanged. After creating
`.venv`, install using its interpreter:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.lock.txt
.\.venv\Scripts\python.exe -m pip install --no-deps -e .
```

Then copy configuration, check the database target and start Docker as above. Throughout the course replace
`live-lab` with `.\.venv\Scripts\python.exe -m live_lab.cli` and `python` with
`.\.venv\Scripts\python.exe` if working without activation.

## 2. Verify PostgreSQL before sending anything

In the same terminal:

```powershell
docker compose ps
docker compose exec postgres psql -U learner -d live_lab
```

The Compose service should be running and healthy. The second command opens **psql**:
SQL now belongs at its `live_lab=#` prompt, not at the PowerShell/Bash prompt.

```sql
SELECT version(),current_database(),current_user;
SHOW transaction_isolation;
SHOW TimeZone;
SELECT table_name FROM information_schema.tables
WHERE table_schema='course' ORDER BY table_name;
```

Expect PostgreSQL 18.x, database `live_lab`, user `learner` and `read committed`.
Record the displayed timezone; `timestamptz` output follows the session timezone.
The four baseline tables are `current_state`, `events`, `outbox`, `receipts`.
Later labs create additional scratch tables. The Docker bootstrap role is a
superuser for convenience; module 11 teaches restricted roles.

Exit psql with `\q` before running shell commands.

## 3. Open four service terminals

Every new terminal must use the same repository root and Python environment.
Replace the example path with your actual checkout path:

```powershell
# Repeat in each PowerShell terminal before its service command.
cd C:\path\to\postgres-learning
.\.venv\Scripts\Activate.ps1
```

```bash
# Repeat in each Bash terminal before its service command.
cd /path/to/postgres-learning
source .venv/bin/activate
```

| Terminal | Command | What to expect |
| --- | --- | --- |
| A: ingestion | `live-lab serve ingest` | `ingest listening on http://127.0.0.1:8000; fault=none` |
| B: receiver | `live-lab serve receiver` | `receiver listening on http://127.0.0.1:8001; fault=none` |
| C: worker | `live-lab worker` | Waits quietly when no work is due; prints JSON for attempts |
| D: commands | Run the next block here | Returns to the shell after the push |

A–C are long-running processes: leave them running while you use D. A new worker
may deliver older backlog immediately if you have used this database before.

## 4. Push and verify ten events

In terminal D, predict how duplicate HTTP calls affect event and receipt counts:

```powershell
live-lab push --count 10 --rate 5 --duplicate-every 2
live-lab sql sql/verify_pipeline.sql
live-lab sql sql/diagnostics.sql
```

The push prints JSON like `{"unique_events": 10, "seconds": 2.1}`. Seconds vary;
this paced simulator is not a throughput benchmark. It sends 15 HTTP requests:
ten new events plus five identical retries. Verification prints one labelled tuple:

```text
('latest simulator run', 'a generated run ID', 10, 10, 10, 10)
```

The last four values are **events, outbox rows, delivered rows, receipts** for the
most recent simulator run. If delivery is still in progress, repeat verification
after a few seconds. Stop other simulators while checking this run. A successful
worker attempt has `"error": null` and `"acknowledged": true`.

Diagnostics prints multiple tuple groups in the same order as
[the SQL file](../../sql/diagnostics.sql): status counts, claimable due work/age,
active and expired leases, sessions, statistics, then sizes. `due=0` and no active
leases mean nothing is claimable right now; delayed retries and dead rows can still
exist. Use verification to establish that this run was delivered. The oldest age
is `None` with no due work.
Statistics are estimates. Verification uses exact counts.

Reruns append a new simulator run; earlier lab data is retained. The verification
query scopes counts to the newest run so you do not need to reset the database.

## 5. Break, recover and pause

Required failure exercise: with services running, use terminal D:

```powershell
docker compose stop postgres
live-lab push --count 1 --rate 1
docker compose up -d --wait
live-lab push --count 1 --rate 1
live-lab sql sql/verify_pipeline.sql
```

The failed push should report an HTTP 503 error and exit unsuccessfully. No durable
success should be reported before commit. Restore PostgreSQL before rerunning;
these are two different simulator runs, not a replay of a retained event key. If
the worker exited after losing its database connection, restart terminal C's
`live-lab worker`. Verify the successful one-event run drains to `(1, 1, 1, 1)`.

To pause: Ctrl+C in A–C, then `docker compose stop`. To resume: `docker compose up -d --wait` and
restart A–C from the repository root. `docker compose down` retains the volume too.
**Destructive scratch-data deletion:** `docker compose down -v` removes the volume;
it is not part of setup, recovery or the normal learning route.

| Symptom | Next step |
| --- | --- |
| Docker pipe/daemon error | Start Docker Desktop/Engine in Linux container mode |
| Host port 5432 is occupied | Choose a free Compose host port and match it in `.env` |
| API port 8000/8001 occupied | Stop the earlier lab process; custom ports also require matching push/delivery URLs |
| `live-lab` cannot be found | Activate this terminal's environment or use the direct interpreter above |
| Verification has fewer receipts | Check worker output and receiver terminal; retry verification after delivery |
| Verification prints nothing | No simulator event has committed in this database; check the connected database and successful push |
| Main lab works but pytest cannot find `live_lab_test` | Follow [module 10](../10-testing/README.md) to create the dedicated test database |

Complete when you can identify the four processes, observe committed rows, explain
duplicate counts and reconnect without deleting data. Save evidence and start
[module 01](../01-model/README.md). The [index](../INDEX.md) explains progress
tracking; [assigned reading](../../docs/references.md) explains what to read next.

## Questions and expected answers

Use the [script guide](../../docs/script-guide.md) to follow commands through
[cli.py](../../src/live_lab/cli.py), the [HTTP server](../../src/live_lab/server.py)
and the [worker](../../src/live_lab/worker.py). The
[verification SQL](../../sql/verify_pipeline.sql) counts this run rather than all
previous data. The [answer sheet](../../docs/answers.md) collects these checkpoints.

**Question:** Which processes do the work, and what survives Python exiting?

**Expected answer:** The simulator sends requests; ingestion validates and asks
PostgreSQL to commit history, state and delivery work. The worker sends queued
events to the receiver, which commits receipts in PostgreSQL. Committed rows
survive those Python processes exiting and normal container stops because the
database uses a persistent volume. An uncommitted transaction does not survive.

**Question:** Why do 15 requests produce ten events and ten receipts?

**Expected answer:** Five requests repeat an existing source/key and identical
content. Ingestion returns the existing event ID without another outbox row.
After delivery drains, ten unique events produce ten unique receipt keys.
Receipts can lag while the worker runs; inspect this run's verification counts.

**Question:** Why is a database outage an HTTP failure, and why is the later push
not a retry of the failed event?

**Expected answer:** Ingestion cannot claim durable success without a database
commit, so an unavailable database produces 503. A fresh simulator invocation
creates fresh keys. A real producer would keep the original body/key and retry
it after recovery, allowing the database to detect a previously committed event.
