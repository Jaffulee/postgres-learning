# Course index

[Repository home](../README.md) | [Plan](PLAN.md) | [References](../docs/references.md)

Use the [script guide](../docs/script-guide.md) to see what each Python/SQL example
does, what it changes and how to interpret its output. The
[answer sheet](../docs/answers.md) links to questions and expected answers in every
module. Compare your reasoning after making a prediction; still record your own
observed results and investigate differences.

Start with [your first lab session](00-setup/README.md). You need basic Python,
terminal use and SQL table/SELECT/INSERT/UPDATE concepts. SQL beginners should first
complete the [official tutorial](https://www.postgresql.org/docs/18/tutorial.html).

## Choose a route and pace

- **Local route:** 00 -> 01 -> ... -> 10 -> 12. PostgreSQL runs locally throughout;
  skip 11 and the cloud/takeover capstone extension. No existing application needed.
- **AWS/takeover extension:** after local modules, add 11 and optional cloud work
  in 12. The takeover tasks apply only if you have an authorised existing pipeline.

Allow 30–60 minutes for setup after software installation. Budget 2–4 hours for a
later module's reading, guided work, failure/recovery and explanation; extensions
and the capstone may take longer. These are estimates, not the duration of the
bundled commands. [Assigned readings](../docs/references.md) have separate estimates.

## What counts as completion

Complete the **core evidence** below, including the failure exercise and an
explanation of the result. Commands demonstrate mechanics; your notes demonstrate
understanding. Optional extensions deepen a topic and can be revisited later.
The capstone deliberately adds learner implementation and measurement beyond the
guided modules. Use its local requirements as your final project, not as extra
requirements for passing every earlier module.

| Module | Core evidence | Optional extension |
| --- | --- | --- |
| [00 Setup](00-setup/README.md) | first-run counts, database failure and reconnect | native PostgreSQL setup |
| [01 Modelling](01-model/README.md) | constraint failures and typed/JSONB explanation | business schema and reference tables |
| [02 Safe SQL](02-safe-sql/README.md) | safe values/identifiers and allowlist rejection | inherited SQL inventory/refactor |
| [03 Ingestion](03-ingestion/README.md) | duplicate, conflicting, late and rollback invariants | enforce equal-version policy |
| [04 Concurrency](04-concurrency/README.md) | blocking, isolation levels and deadlock recovery | worked serializable retry example |
| [05 Delivery](05-delivery/README.md) | two workers, HTTP 500 exhaustion and safe replay | timeout/crash and receiver-ordering examples |
| [06 Scale](06-scale/README.md) | bounded 10k COPY, two batch sizes and rollback explanation | 100k/1m, INSERT comparison, mixed load |
| [07 Reads](07-reads/README.md) | bad query, correct/incomplete index plans and costs | keyset, BRIN and write-rate measurements |
| [08 Retention](08-retention/README.md) | pruning, missing partition, schedule and dedup lifetime | detach/export and DELETE comparison |
| [09 Operations](09-operations/README.md) | diagnostics, VACUUM, backlog notes and restore | old snapshots, tuning, pg_stat_statements |
| [10 Testing](10-testing/README.md) | full tests, failure matrix and regression test | crash/flood drills and Lambda contracts |
| [11 RDS/Lambda](11-rds-lambda/README.md), AWS route only | TLS, roles, connection budget and restore | inherited Lambda refactor and multi-DB recovery |
| [12 Capstone](12-capstone/README.md) | measured local pipeline and recovery report | AWS deployment/takeover report |

## Keep progress locally

Create local copies once, from repository root. Preserve existing notes on reruns.

```powershell
Copy-Item docs/progress-template.md artifacts/progress.md
Copy-Item docs/evidence-template.md artifacts/00-setup.md
```

```bash
cp docs/progress-template.md artifacts/progress.md
cp docs/evidence-template.md artifacts/00-setup.md
```

Edit `artifacts/progress.md`: change a Markdown `- [ ]` to `- [x]` when you can
explain the core evidence. Copy the evidence template to a new filename for each
module and write predictions before running commands. `artifacts/` is ignored by
Git; notes persist locally but are not uploaded. Back up notes separately if needed.
Each copied template's links work from that directory too.

## Where to run commands

Every lab follows **predict -> run -> observe -> explain -> break -> fix**.
Run commands at repository root in an activated Python environment. SQL files run
with `live-lab sql PATH`; interactive two-session labs run in `psql`. For explicit
transactions, VACUUM, concurrent index operations and session timing, use psql;
the CLI sends a complete file as a single PostgreSQL query message.
Shell fences marked `powershell` usually also work in Bash when using `live-lab`,
Python or Docker; environment variables, file copies and activation have separate
shell-specific instructions. SQL fences belong in psql, Python fences in a Python
file/shell. Replace uppercase placeholders before executing a snippet. In psql,
`\q` exits, Ctrl+C cancels a waiting statement, and `ROLLBACK;` ends an aborted
transaction. [Setup](00-setup/README.md) explains terminal roles and restarting.

Keep predictions and actual results in local `artifacts/` using
[the evidence template](../docs/evidence-template.md). Completing a module means
explaining its invariant and failure, not simply copying commands. Commands that
destroy lab data are explicitly labelled; do not run against production databases.
