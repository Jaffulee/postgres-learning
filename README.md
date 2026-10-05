# PostgreSQL live-data course

Learn PostgreSQL by building and breaking a live application pipeline: API pushes,
append-only event history, current state, and reliable outbound API delivery.
Python makes experiments runnable; explicit SQL keeps database behaviour visible.
AWS RDS PostgreSQL is the cloud endpoint, with a Python Lambda takeover lab.

**Start with the [course index](course/INDEX.md)** or the
[setup walkthrough](course/00-setup/README.md).

## Quick start

Requires Python 3.12+ and a running Docker engine with Compose v2.
Run from this repository root. PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.lock.txt
python -m pip install --no-deps -e .
Copy-Item .env.example .env
docker compose up -d --wait
live-lab init
```

In three activated terminals run `live-lab serve ingest`,
`live-lab serve receiver`, and `live-lab worker`. In a fourth:

```powershell
live-lab push --count 100 --rate 20
live-lab sql sql/diagnostics.sql
```

Keep `.env` local. Demo APIs bind to localhost and have no authentication; they
are learning tools. No AWS resources are created by these commands.

## Navigation

- [Full course and completion checklist](course/INDEX.md)
- [Implementation plan](course/PLAN.md)
- [Required software, libraries and version policy](docs/requirements.md)
- [Architecture and delivery guarantees](docs/architecture.md)
- [Existing Lambda pipeline takeover and safe SQL](course/11-rds-lambda/README.md)
- [Debugging runbook](docs/runbook.md)
- [Implementation and usability assessment](docs/review.md)
- [Official documentation and supplementary courses](docs/references.md)

Use the learning loop throughout: **predict -> run -> observe -> explain -> break
-> fix**. Start at 10,000 synthetic rows; million-row experiments are opt-in.
See [validation](docs/validation.md) for what has actually been tested here.
