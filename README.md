# PostgreSQL live-data course

Learn PostgreSQL by building and breaking a live application pipeline: API pushes,
append-only event history, current state, and reliable outbound API delivery.
Python makes experiments runnable; explicit SQL keeps database behaviour visible.
The main route runs locally with Docker. An optional cloud lab covers AWS RDS
for PostgreSQL and taking over a Python Lambda pipeline.

**Start here: [your first lab session](course/00-setup/README.md).** It covers
getting the repository, installing the tools, opening the service terminals and
checking your first delivered events. Then follow the [course index](course/INDEX.md).

## Who this course is for

You should be comfortable with a terminal, basic Python and SQL `SELECT`, `INSERT`,
`UPDATE`, tables and keys. PostgreSQL-specific transactions, plans and operations
are taught through experiments. If SQL is new to you, begin with the
[official PostgreSQL tutorial](https://www.postgresql.org/docs/18/tutorial.html)
and the [practice guide](docs/references.md).

You will build and explain durable ingestion, late/duplicate events, leased
delivery, slow-query diagnosis and indexing, retention and recovery. The local
course needs Python 3.12+, Git and Docker with Compose v2; see
[requirements](docs/requirements.md) before installing anything.

## Choose your route

- **Local PostgreSQL:** modules 00–10, then the local capstone in 12. No AWS account
  or existing Lambda application is required.
- **AWS and Lambda:** complete the local route, then module 11 and the optional
  cloud/takeover capstone work. Use only an authorised sandbox.

The [index](course/INDEX.md) distinguishes guided exercises from optional extensions
and explains how to keep your progress and evidence. Setup typically takes 30–60
minutes once software is installed; allow additional time for Docker installation.
Later modules can take 2–4 hours including readings, experiments and explanation.

Keep `.env` local. Demo APIs bind to localhost and have no authentication; they
are learning tools. No AWS resources are created by these commands.

## Navigation

- [Full course and completion checklist](course/INDEX.md)
- [Example scripts: actions, output and prerequisites](docs/script-guide.md)
- [Questions and expected answers](docs/answers.md)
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
