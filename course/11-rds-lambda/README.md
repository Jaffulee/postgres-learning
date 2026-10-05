# 11 - RDS endpoint and Python Lambda pipeline takeover

[Previous](../10-testing/README.md) | [Index](../INDEX.md) | [Next](../12-capstone/README.md)

Prerequisites: local modules, AWS account and authorised access to a **sandbox**
RDS instance. Cloud resources cost money. This course supplies an inspection and
deployment procedure; it does not create or modify your AWS resources automatically.
Predict what remains PostgreSQL behaviour and what becomes infrastructure behaviour.

## Select and connect to RDS

Inspect current engine availability in your region with AWS CLI v2:

```powershell
aws sts get-caller-identity
aws rds describe-db-engine-versions --engine postgres --region eu-west-2 --query 'DBEngineVersions[].EngineVersion' --output table
aws rds describe-db-instances --region eu-west-2 --query 'DBInstances[].{Name:DBInstanceIdentifier,Engine:EngineVersion,Host:Endpoint.Address,Port:Endpoint.Port}' --output table
```

Choose a supported major/minor from those results, consulting the
[release calendar](https://docs.aws.amazon.com/AmazonRDS/latest/PostgreSQLReleaseNotes/postgresql-release-calendar.html).
Match your local engine major. Provision a small PostgreSQL sandbox through your
organisation's approved console/IaC procedure: private subnet placement, storage
encryption, backups, deletion protection and explicit tags/budget. Use a security
group allowing PostgreSQL only from the authorised application security group.
Local access needs an approved VPN, bastion tunnel or session-manager path; do not
make a private DB public merely to run this course. Lambda VPC networking must reach
both RDS and the outbound APIs (NAT/private endpoints as appropriate).

Download the current [AWS CA bundle](https://truststore.pki.rds.amazonaws.com/global/global-bundle.pem).
Use the real RDS hostname and `sslmode=verify-full`, not just encryption without
hostname validation. For a tunnel, preserve the hostname used for verification
with the appropriate libpq host/hostaddr configuration.

```text
DATABASE_URL=host=YOUR_RDS_ENDPOINT port=5432 dbname=live_lab user=course_app sslmode=verify-full sslrootcert=C:/path/global-bundle.pem
PGPASSWORD=your-local-sandbox-secret
```

Prefer a managed secret in Lambda. Percent-encode special characters if using a URL;
libpq keyword configuration avoids that pitfall. Never commit actual secrets.
Connect with a schema-owner/migration role to run `live-lab init` once, then grant
the runtime role only necessary privileges (psql, executed by the owner):

```sql
GRANT CONNECT ON DATABASE live_lab TO course_app;
GRANT USAGE ON SCHEMA course TO course_app;
GRANT SELECT,INSERT ON course.events TO course_app;
GRANT SELECT,INSERT,UPDATE ON course.current_state,course.outbox TO course_app;
GRANT SELECT,INSERT ON course.receipts TO course_app;
GRANT USAGE,SELECT ON ALL SEQUENCES IN SCHEMA course TO course_app;
```

The role must already exist through your authorised account procedure. Split ingress,
worker and receiver roles for real services. Runtime roles should not own tables or
create schema objects; generation/partition labs use the sandbox owner separately.
Set default privileges for future migrations deliberately. RDS does not provide a
normal PostgreSQL superuser or host filesystem access; use client-side COPY/backup.

Validate before any data push:

```sql
SELECT version(),current_user;
SELECT ssl,version,cipher FROM pg_stat_ssl WHERE pid=pg_backend_pid();
```

Expect SSL true and the intended role. Run a small synthetic push and compare module
03/05 invariants. Record network round-trip overhead separately from engine time.
Evaluate Multi-AZ availability, replicas and replica lag; read-after-write against
an asynchronous replica can return stale data. Restore to a new sandbox instance
with point-in-time recovery, compare counts/projections and practise reconnecting.
Document cleanup using your approved procedure, including retained snapshots/storage.
Use [Database Insights](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_DatabaseInsights.html)
and CloudWatch for current monitoring options; check retention and tier pricing.

## Take over an existing Lambda pipeline

Before changing it, create an inventory with one row per function/SQL call site:

| Field | What to record |
| --- | --- |
| Trigger | API Gateway, queue, schedule, stream; batching and retry semantics |
| Database | endpoint/database/schema, writer vs replica, owning team |
| SQL | read/write, identifier/value input sources, parameterisation |
| Transaction | connection creation, autocommit, commit/rollback, external calls |
| Integrity | keys, constraints, ordering, idempotency and payload versions |
| Failure | SQLSTATE handling, retries, DLQ, replay and reconciliation |
| Capacity | reserved concurrency, connections per invocation, duration/timeout |
| Visibility | request/event key, SQL timing, affected rows, redacted logs |

Trace one input end-to-end with synthetic data. Capture a baseline test before
rewriting SQL strings. Module 02 handles binding values and allowlisted identifiers.
Move reusable SQL into readable fixed templates or `.sql` files; preserve schema
qualification, transaction boundaries and expected row counts. Review optional
filters, IN lists, dynamic UPDATE fields and tenant-selected tables carefully.

Lambda exercise: create a small adapter around `ingest` using an explicit
`with connection.transaction()` boundary and return success only after commit.
Do not require the local HTTP server in Lambda. Package Psycopg binary wheels for
the Lambda Linux architecture/runtime, not this Windows virtualenv; build with an
appropriate Lambda/SAM container and test cold starts. Verify the chosen runtime's
support schedule and driver wheel support before deployment.

Warm invocations may reuse connections, but freeze/thaw, failover and stale sockets
mean reuse is an optimisation, not a correctness guarantee. Roll back after failures,
set connect/statement/lock timeouts shorter than the invocation budget and reconnect
when needed. Reconnect after an ambiguous commit requires idempotent replay.
Avoid keeping a transaction open across invocations or external HTTP.

Connection budget: sum `max concurrent invocations * connections per invocation`
across **all** functions/services, then reserve capacity for operations and migrations.
Inspect max_connections and actual pg_stat_activity counts. Bound concurrency;
evaluate RDS Proxy or pooling with session pinning and transaction behaviour measured,
not assumed. A large per-process pool multiplied by Lambda concurrency can exhaust RDS.

Multiple databases: commits on DB A and DB B are independent. Inject failure between
them in a sandbox, identify the partial state and design outbox/inbox + reconciliation.
Do not label a pair of local commits atomic. If the source is SQS, compare partial
batch responses, visibility timeout and redrive policies to the same idempotency model.

Complete when you have a connection budget, one safely refactored SQL call site with
tests, a multi-database failure plan and an RDS restore checklist. Read
[Lambda/RDS](https://docs.aws.amazon.com/lambda/latest/dg/services-rds.html),
[Psycopg parameters](https://www.psycopg.org/psycopg3/docs/basic/params.html) and
[RDS SSL](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/PostgreSQL.Concepts.General.SSL.html).
