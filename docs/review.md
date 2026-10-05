# Implementation and usability review

[Home](../README.md) | [Index](../course/INDEX.md) | [Validation](validation.md)

Reviewed 2026-10-05 with independent implementation and course reviewers.

The repository is a coherent intermediate PostgreSQL course. Its strongest feature
is the small, runnable pipeline with visible SQL transactions: duplicate detection,
history, version-guarded projection and outbox insertion share one transaction.
Delivery happens after lease commit, and completion is fenced by a UUID token.
Tests check rollback, concurrent duplicates, late events and stale acknowledgments.
The course correctly distinguishes atomic ingestion, event order and at-least-once
HTTP effects. No blocking defect was found in those transaction paths.

All 13 modules contain prerequisites, predictions, failure exercises, completion
criteria and official documentation. Navigation works. The terse exercise style
fits learners who know basic SQL and can use multiple terminals; beginners will
need the linked PostgreSQL tutorial and more guided examples.

## Improvements implemented

| Finding | Change |
| --- | --- |
| Invalid JSON values could be reported as database outages | Validate UTF-8, NUL, non-finite numbers and nesting before SQL; regression coverage |
| Partial request bodies could leave threads waiting indefinitely | Socket inactivity timeout, explicit 408 and real HTTP regression check |
| BRIN range became empty after a pause | Capture a dataset-relative cutoff; smoke-run the SQL |
| Due count included work held by active workers | Count claimable rows and report active/expired leases separately |
| Crash drill lacked executable instructions | Add an example, shared scratch configuration and verification queries |
| Blocked PowerShell activation left installation ambiguous | Provide direct environment-interpreter installation commands |
| Native database support lacked command guidance | Explain native client substitutions and restore path differences |
| CLI help did not explain subcommands | Add descriptions and clarify worker `--once` |
| HTTP failure semantics had little automated coverage | Exercise injected 500 and a receipt committed after sender timeout |
| Validation depended on local execution | Add CI on Python 3.12/3.14 with disposable PostgreSQL 18, tests and link checks |
| Retry and receiver ordering drills required translating prose into commands | Add optional runnable examples with rollback, retry exhaustion and concurrent version tests |

JSON guidance checked against [Python JSON documentation](https://docs.python.org/3/library/json.html)
and [PostgreSQL 18 JSON types](https://www.postgresql.org/docs/18/datatype-json.html)
on 2026-10-05. Transaction guidance checked against
[Psycopg transactions](https://www.psycopg.org/psycopg3/docs/basic/transactions.html).

## Suggested next work

The [learner onboarding](../course/00-setup/README.md) now provides a single entry
path, shell-specific setup, terminal roles and exact first-run verification.
The index separates local/AWS routes and core/optional evidence, with local progress
tracking. Early SQL/concurrency/partition/COPY exercises are scaffolded, and the
reading guide assigns specific sections and supplementary practice per module.
Module 07 includes a repeatable temporary-table slow-query/index-fix case.

1. Before adapting this demo into a deployed service, implement schema migrations,
   bounded request concurrency, authentication and a claim-time crash limit.
   These are already identified as production work or course exercises; expanding
   them automatically would change the course's deliberately small baseline.

Execution coverage and limitations are recorded in the validation document. Local
success does not validate RDS networking, Lambda deployment or saturation behavior.
