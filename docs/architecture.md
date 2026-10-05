# Pipeline and guarantees

[Index](../course/INDEX.md)

```mermaid
flowchart LR
  P[Python push simulator / Lambda] --> I[Ingestion API]
  I --> T[PostgreSQL transaction]
  T --> E[Event history]
  T --> C[Current state]
  T --> O[Outbox]
  O --> W[Leased Python worker / Lambda]
  W --> R[Receiving application]
  R --> D[Durable receipt + side effect]
```

Ingestion commits event history, a version-guarded projection and an outbox row
together. `(source,event_key)` identifies a retry. An identical replay returns the
original ID; different content returns HTTP 400. Version is a positive monotonic
**per entity** producer sequence, not a timestamp. Late events remain in history
and are delivered, but cannot overwrite higher-version current state. Equal versions
with different keys currently keep the first projection: the takeover lab asks you
to choose and enforce an explicit policy. Payloads carry a schema version by convention;
the baseline validates object shape, not business payload fields.
Malformed encodings, excessive nesting, non-finite numbers, NUL and unsupported
Unicode strings return HTTP 400 before database access. Request reads have a
10-second socket inactivity timeout and return HTTP 408 if the body stalls.

Workers commit a 30-second lease before a five-second HTTP attempt. `SKIP LOCKED`
allows competing workers to claim different rows. UUID tokens fence completion so
old workers cannot acknowledge reassigned leases. Attempts back off and become
`dead` after five failed HTTP responses. Expired leases are reclaimable. Repeated
worker crashes can exceed five claims because the threshold applies at finish;
implement a claim-time poison policy as a hardening exercise.

Delivery is **at least once**. A receiver can commit while its response or worker
acknowledgement is lost. Its side effect must be idempotent for the delivery key.
The demo receipt is the side effect and commits in the receiver transaction.
Outbound messages include entity/version metadata, but competing workers do not
guarantee entity order. A real receiver needs a version guard or reconciliation.

There is no atomic transaction across independent PostgreSQL databases or HTTP.
Use independent inbox/outbox boundaries, reconciliation and compensation. Identity
values are neither gapless nor commit-order clocks. Demo delivery keys are scoped
to one database and receiver; across databases use stable pipeline/source identity
and original event keys.

The HTTP adapter opens one connection per request to make the baseline visible.
It is not a production Lambda service. Production work includes authentication,
bounded concurrency, secrets rotation, metrics, payload schemas and migrations.
Keep HTTP outside database transactions. Scale labs use a separate measurements
table so a million-row storage experiment never creates a million outbound calls.
