# Requirements and reproducibility

[Index](../course/INDEX.md) | [Setup](../course/00-setup/README.md)

Documentation and package metadata reviewed 2026-10-05. Target stable PostgreSQL
18; match the local major to the RDS major you select. Check actual region
availability rather than assuming every RDS version is offered.

| Software | Requirement | Purpose |
| --- | --- | --- |
| Python | 3.12+; interpreter here: 3.14 | CLI, simulated HTTP, tests |
| pip and venv | shipped with Python | isolated dependencies |
| PostgreSQL | 18 via Docker or native installation | engine and SQL labs |
| Docker Desktop / Engine | Linux containers; Compose v2 | local database |
| psql | 18 client, included in container | two-session experiments |
| Git | CLI | exercise checkpoints |
| AWS CLI | v2; optional until module 11 | cloud inspection |
| AWS account | optional until module 11 | charged RDS experiments |
| pg_dump / pg_restore | matching major or supported newer client | restore lab |

On Windows Docker Desktop normally requires WSL2 or Hyper-V and virtualisation.
Installers: [Python](https://www.python.org/downloads/),
[Docker Desktop](https://docs.docker.com/desktop/setup/install/windows-install/),
[PostgreSQL](https://www.postgresql.org/download/),
[AWS CLI v2](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html).
Native PostgreSQL works too: create `live_lab` and point `DATABASE_URL` to it.
The walkthrough uses Docker. For native installations, replace
`docker compose exec postgres psql -U learner -d live_lab` with
`psql -h 127.0.0.1 -U learner -d live_lab`, using your configured role and port.
Likewise run `createdb`, `pg_dump` and `pg_restore` directly with host, role and
port options; create the dedicated `live_lab_test` database for integration tests.
Docker container file paths in the restore exercise need local equivalents.
No Node.js, web framework, ORM, GUI, Terraform or AWS SDK is required.

| Python library | Use |
| --- | --- |
| psycopg[binary] 3.x | SQL, transactions, streaming COPY; binary libpq included |
| python-dotenv 1.x | local `.env`; real environment wins |
| pytest 9.x | unit and dedicated-database integration checks |

`pyproject.toml` declares compatible ranges. `requirements.lock.txt` pins the
resolved environment including test dependencies; it is a version snapshot,
not a hash-verified cross-platform lock. Install using the README commands.
The current lock pins Psycopg and its binary package to `3.3.6`. The
[Psycopg documentation](https://www.psycopg.org/psycopg3/docs/basic/install.html)
is rolling and showed `3.3.7.dev1` when checked on 2026-10-05. Use the course's
tested APIs and avoid examples requiring a newer release. Check your active
environment with `python -m pip show psycopg psycopg-binary`; both should report
`3.3.6` after installing this lock. The [reading guide](references.md) maps the
relevant documentation sections to each module.
The standard library supplies HTTP, JSON, UUIDs and timing. Pooling is an optional
exercise: `python -m pip install "psycopg[pool]>=3.3,<4"`.
Do not add a large pool per Lambda without a connection budget.

Refresh deliberately in a clean environment:

```powershell
python -m pip install --upgrade -e '.[test]'
python -m pip freeze --exclude-editable | Set-Content -Encoding utf8 requirements.lock.txt
python -m pytest
```

Then run database tests and review the diff. `postgres:18` tracks minor updates;
record `SELECT version()` and the image digest with benchmark results. Pin a digest
for strict replay. PostgreSQL 18 Docker data is mounted at `/var/lib/postgresql`
following the [official image guidance](https://hub.docker.com/_/postgres).
