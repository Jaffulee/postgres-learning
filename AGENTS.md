# Repository working guide

This repository is a PostgreSQL-first interactive course for append-heavy API
ingestion and application delivery, with AWS RDS PostgreSQL as its cloud target.

- Work on feature branches for improvements and fixes; do not commit or push
  directly to `main`. Commit frequently in focused, validated increments.
- Push feature branches and open GitHub pull requests with the problem, change,
  test evidence and limitations. Leave merging to the user unless explicitly
  authorised. If PR creation is unavailable, report that and provide a compare link.

- Read `course/PLAN.md` and `course/INDEX.md` before changing course structure.
- Keep SQL explicit, transaction boundaries visible, and labs runnable locally.
- Every module needs prerequisites, commands, predicted/observed results, failure
  exercises, acceptance criteria, and links to official documentation.
- Maintain relative navigation links and the requirements/setup instructions.
- Use synthetic data only. Bind demo services to localhost. Never commit secrets.
- Never reset a database or create chargeable AWS infrastructure automatically.
- Preserve the distinction between durable ingestion, event ordering, and
  at-least-once delivery. Do not claim exactly-once HTTP effects.
- Keep large benchmarks opt-in, bounded in memory, and reproducible.
- Verify current package/docs guidance against primary sources; record the date.
- Use subagents to review substantive plans and implementations. Reviewers should
  report concrete defects and independently check commands and learning outcomes.
- Run unit tests and link checks; run PostgreSQL integration tests when a database
  is available. Report skipped checks and environmental limitations honestly.
