# Experiment evidence template

[Index](../course/INDEX.md)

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
