# 00 - Set up an observable lab

[Index](../INDEX.md) | [Next: model](../01-model/README.md)

Prerequisites: [requirements](../../docs/requirements.md); no AWS account needed.
Predict which process owns the SQL execution and what remains after Python exits.

Follow the root [quick start](../../README.md). If PowerShell activation is blocked,
use `.\.venv\Scripts\python.exe -m live_lab.cli` instead of `live-lab` without
changing system policy. Install into the environment without activation using:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.lock.txt
.\.venv\Scripts\python.exe -m pip install --no-deps -e .
.\.venv\Scripts\python.exe -m live_lab.cli init
```

Run the copy/configuration and Docker startup steps before `init`.
On macOS/Linux use `source .venv/bin/activate` and
`cp .env.example .env`; other commands are identical.

Inspect the engine:

```powershell
docker compose ps
docker compose exec postgres psql -U learner -d live_lab
```

Inside psql:

```sql
SELECT version(),current_database(),current_user;
SHOW transaction_isolation;
SHOW TimeZone;
SELECT table_name FROM information_schema.tables WHERE table_schema='course';
```

Expect four course tables: events, current_state, outbox and receipts. The local
Docker bootstrap role is a superuser for convenience; module 11 restricts it.
Start the three services from the README, push 100 events and run diagnostics.
Stop services with Ctrl+C. `docker compose down` retains the volume; `up -d --wait`
reuses it. Deliberate scratch-data deletion: `docker compose down -v` removes it.

Break: stop PostgreSQL while the API runs; push one event and observe failure.
Fix: restart, then rerun. No durable success should have been reported before commit.
Troubleshoot Docker pipe errors by starting Docker Desktop in Linux container mode;
for port conflicts, change both Compose's host port and `.env`.

Complete when you can identify the host process, DB session and durable tables, and
reconnect without resetting data. Read [Psycopg installation](https://www.psycopg.org/psycopg3/docs/basic/install.html).
