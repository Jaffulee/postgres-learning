# Experiment evidence template

[Index](../course/INDEX.md)

Copy this template to `artifacts/00-setup.md` (then a new filename for each module).
Edit your copy; do not overwrite earlier observations. Start with your prediction,
then fill in actual results and the failure/fix. Fields irrelevant to the module
can say "not applicable". Use [progress](../docs/progress-template.md) to track sessions.

Use the [answer sheet](../docs/answers.md) to compare your reasoning and the
[script guide](../docs/script-guide.md) to identify each command's inputs and
side effects. Expected answers are predictions, not observed evidence: record
what actually happened, including differences, skipped checks and your explanation.

- Module, UTC date, Git commit and engine version:
- Hypothesis and prediction:
- Dataset rows, payload size, distribution, late/duplicate fractions:
- Hardware / RDS instance class / storage / connection count:
- Exact command and transaction/isolation settings:
- Observed rows, SQLSTATE, timing, plan and buffers:
- Repetitions and cold/warm cache distinction:
- Failure injected and invariant that held or failed:
- Fix and rerun result:
- Remaining uncertainty / next measurement:

For load labs record rows/sec, batch latency, read p50/p95/p99, delivery throughput,
oldest due age, table/index size and CPU/I/O. Use a consistent sample count, include
failures in the denominator and state whether rate limiting is included in timing.
