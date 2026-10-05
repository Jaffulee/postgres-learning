# PostgreSQL + AWS RDS Dynamic Learning Course

## Python-Driven OLTP and Database Engineering Self-Study Plan

## 1. Purpose

The aim of this project is to learn PostgreSQL as a **transactional database system**, rather than simply learning PostgreSQL syntax.

The course uses:

- Python as the application and experimentation layer
- PostgreSQL as the database engine
- Docker for an easy local PostgreSQL environment
- Psycopg 3 as the Python PostgreSQL driver
- SQL written explicitly rather than hidden behind an ORM
- pytest for repeatable experiments
- generated data for performance experiments
- multiple Python processes/threads for concurrency experiments
- AWS RDS PostgreSQL later in the course
- PostgreSQL system views for observing database behaviour

The central project will be a small **OLTP order-processing application**.

The application itself is deliberately simple. The complexity comes from progressively introducing real database-engineering concerns:

- relational modelling
- constraints
- transactions
- atomicity
- consistency
- isolation
- durability
- concurrent users
- race conditions
- MVCC
- locks
- deadlocks
- transaction isolation levels
- indexing
- query planning
- statistics
- VACUUM
- autovacuum
- connection management
- retries
- idempotency
- performance
- monitoring
- failure recovery
- AWS RDS operation

The goal is not simply to produce working Python code.

The goal is to understand **why the database behaves the way it does**.

---

# 2. Guiding Principle

For each concept, use the following learning cycle:

```text
UNDERSTAND
    ↓
PREDICT
    ↓
CREATE AN EXPERIMENT
    ↓
RUN IT
    ↓
OBSERVE POSTGRESQL
    ↓
EXPLAIN THE RESULT
    ↓
BREAK IT DELIBERATELY
    ↓
FIX IT
```

For example, when learning locking:

1. predict what two concurrent transactions will do;
2. run them from Python;
3. inspect the blocking sessions;
4. explain why one transaction waits;
5. deliberately create a deadlock;
6. observe PostgreSQL detecting it;
7. redesign the transaction.

This approach should be used throughout the project.

---

# 3. Learning Objectives

By the end of the course, you should be able to explain and practically demonstrate:

## PostgreSQL fundamentals

- databases
- schemas
- tables
- rows
- PostgreSQL data types
- primary keys
- foreign keys
- unique constraints
- check constraints
- sequences and identity columns

## OLTP fundamentals

- what OLTP systems optimise for
- OLTP versus OLAP workloads
- normalisation
- transaction boundaries
- data integrity
- short-running transactions
- concurrent modification
- low-latency access patterns

## Transactions

- `BEGIN`
- `COMMIT`
- `ROLLBACK`
- savepoints
- atomicity
- transaction boundaries
- failed transactions
- Python transaction handling

## Concurrency

- MVCC
- snapshots
- row versions
- row locks
- table locks
- blocking
- deadlocks
- race conditions
- lost updates
- write conflicts
- transaction isolation

## Performance

- indexes
- composite indexes
- partial indexes
- covering indexes
- index selectivity
- sequential scans
- index scans
- bitmap scans
- nested-loop joins
- hash joins
- merge joins
- query planner statistics
- `EXPLAIN`
- `EXPLAIN ANALYZE`
- buffer usage

## PostgreSQL internals

- live tuples
- dead tuples
- MVCC row versions
- VACUUM
- autovacuum
- ANALYZE
- table bloat
- transaction IDs

## Application design

- connection handling
- connection pooling
- parameterised SQL
- retries
- idempotency
- safe concurrency patterns
- application/database responsibility boundaries

## AWS RDS

- RDS PostgreSQL architecture
- endpoints
- VPCs
- security groups
- parameter groups
- backups
- snapshots
- point-in-time recovery
- monitoring
- Multi-AZ
- read replicas
- connection management

---

# 4. Architecture

Initially:

```text
┌───────────────────────────┐
│ Local Python Application  │
└──────────────┬────────────┘
               │
            Psycopg
               │
               ▼
┌───────────────────────────┐
│ PostgreSQL Docker         │
│ localhost:5432            │
└───────────────────────────┘
```

Later:

```text
┌───────────────────────────┐
│ Local Python Application  │
└──────────────┬────────────┘
               │
        encrypted connection
               │
               ▼
┌───────────────────────────┐
│ AWS RDS PostgreSQL        │
│ VPC / Security Group      │
└───────────────────────────┘
```

One important principle is:

> Keep the application approximately the same when moving from local PostgreSQL to RDS.

The database connection configuration should change, but the application should not need to be rewritten.

This reinforces the distinction between:

```text
PostgreSQL
    database engine

AWS RDS PostgreSQL
    managed infrastructure hosting PostgreSQL
```

---

# 5. Recommended Project Structure

```text
postgres-learning/
│
├── README.md
│
├── pyproject.toml
├── .env
├── .env.example
├── .gitignore
├── docker-compose.yml
│
├── sql/
│   ├── 001_schema.sql
│   ├── 002_seed.sql
│   ├── 003_indexes.sql
│   └── experiments/
│
├── src/
│   ├── __init__.py
│   │
│   ├── config.py
│   ├── db.py
│   │
│   ├── repositories/
│   │   ├── customers.py
│   │   ├── products.py
│   │   ├── inventory.py
│   │   ├── orders.py
│   │   └── payments.py
│   │
│   ├── services/
│   │   ├── checkout.py
│   │   └── payments.py
│   │
│   └── monitoring/
│       ├── activity.py
│       ├── locks.py
│       └── statistics.py
│
├── experiments/
│   ├── 01_transactions.py
│   ├── 02_rollback.py
│   ├── 03_concurrent_updates.py
│   ├── 04_race_condition.py
│   ├── 05_row_locking.py
│   ├── 06_isolation_levels.py
│   ├── 07_deadlock.py
│   ├── 08_indexing.py
│   ├── 09_query_plans.py
│   ├── 10_vacuum.py
│   └── 11_load_test.py
│
├── scripts/
│   ├── create_database.py
│   ├── reset_database.py
│   ├── generate_data.py
│   └── inspect_database.py
│
└── tests/
    ├── test_orders.py
    ├── test_inventory.py
    ├── test_transactions.py
    └── test_concurrency.py
```

Do not build all of this immediately.

Create the directories as they become necessary.

---

# 6. Python Environment

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it.

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
source .venv/bin/activate
```

Install the initial dependencies:

```bash
pip install psycopg[binary] python-dotenv pytest
```

Useful later:

```bash
pip install psycopg-pool
```

Optional:

```bash
pip install faker
```

Faker can be useful for generating realistic customers, products and orders, although ordinary Python generation is sufficient.

---

# 7. Local PostgreSQL

Use Docker Compose initially.

Example:

```yaml
services:

  postgres:
    image: postgres:18

    environment:
      POSTGRES_DB: shop
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres

    ports:
      - "5432:5432"

    volumes:
      - postgres_data:/var/lib/postgresql

volumes:
  postgres_data:
```

Start PostgreSQL:

```bash
docker compose up -d
```

Stop it:

```bash
docker compose down
```

Destroy the database volume when you deliberately want a completely clean database:

```bash
docker compose down -v
```

Being able to destroy and recreate the environment is useful for experiments.

---

# 8. Configuration

Use environment variables rather than hardcoding credentials.

Example `.env`:

```text
DB_HOST=localhost
DB_PORT=5432
DB_NAME=shop
DB_USER=postgres
DB_PASSWORD=postgres
```

Never commit real AWS credentials or production passwords.

An initial connection module might look conceptually like:

```python
import os

import psycopg
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    return psycopg.connect(
        host=os.environ["DB_HOST"],
        port=os.environ["DB_PORT"],
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
    )
```

Avoid introducing SQLAlchemy initially.

Using Psycopg directly makes transaction boundaries, cursors, SQL, connections and database behaviour visible.

An ORM can be studied later.

---

# 9. Core Database Project

Build a miniature order-processing system.

The starting schema should contain approximately:

```text
customers

products

inventory

orders

order_items

payments
```

Potential relationships:

```text
customers
    │
    └──── orders
              │
              ├──── order_items ──── products
              │
              └──── payments

products
    │
    └──── inventory
```

---

# 10. Suggested Schema

Start with something resembling:

```sql
CREATE TABLE customers (
    customer_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email text NOT NULL UNIQUE,
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE products (
    product_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    sku text NOT NULL UNIQUE,
    name text NOT NULL,
    price numeric(12, 2) NOT NULL,
    CHECK (price >= 0)
);

CREATE TABLE inventory (
    product_id bigint PRIMARY KEY
        REFERENCES products(product_id),
    quantity_available integer NOT NULL,
    CHECK (quantity_available >= 0)
);

CREATE TABLE orders (
    order_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id bigint NOT NULL
        REFERENCES customers(customer_id),
    status text NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE order_items (
    order_id bigint NOT NULL
        REFERENCES orders(order_id),
    product_id bigint NOT NULL
        REFERENCES products(product_id),
    quantity integer NOT NULL,
    unit_price numeric(12, 2) NOT NULL,

    PRIMARY KEY (order_id, product_id),

    CHECK (quantity > 0),
    CHECK (unit_price >= 0)
);

CREATE TABLE payments (
    payment_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_id bigint NOT NULL
        REFERENCES orders(order_id),
    amount numeric(12, 2) NOT NULL,
    status text NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),

    CHECK (amount >= 0)
);
```

Do not treat this schema as final.

Part of the course is discovering its weaknesses.

---

# 11. Phase 1 — PostgreSQL Foundations

## Objective

Become comfortable interacting with PostgreSQL from Python.

## Learn

- connection
- cursor
- parameterised queries
- SELECT
- INSERT
- UPDATE
- DELETE
- RETURNING
- PostgreSQL data types
- constraints

## Exercises

Write Python functions for:

```python
create_customer(...)
create_product(...)
set_inventory(...)
get_product(...)
create_order(...)
get_order(...)
```

Use parameterised queries:

```python
cursor.execute(
    """
    SELECT product_id, name, price
    FROM products
    WHERE product_id = %s
    """,
    (product_id,),
)
```

Do not build SQL using:

```python
f"SELECT ... WHERE product_id = {product_id}"
```

### Questions to answer

- Why do parameterised statements matter?
- What happens when a unique constraint is violated?
- What exception does Python receive?
- What happens to the surrounding transaction?
- Why should the database enforce some rules instead of Python?

---

# 12. Phase 2 — Relational and OLTP Modelling

## Objective

Understand why transactional schemas are designed differently from analytical schemas.

Study:

- entities
- relationships
- primary keys
- foreign keys
- candidate keys
- normalisation
- functional dependencies
- update anomalies
- insert anomalies
- delete anomalies

Take a deliberately bad table:

```text
order_id
customer_name
customer_email
product_1
product_1_price
product_2
product_2_price
payment_status
```

Identify its problems.

Normalise it.

Then compare your result with the project schema.

### Questions

- Why is customer information separated from orders?
- Why should `unit_price` exist on `order_items` when `products.price` exists?
- Should historical orders change if the current product price changes?
- What business rules belong in constraints?
- What rules belong in application logic?

---

# 13. Phase 3 — Transactions and ACID

This is the beginning of the most important part of the course.

Create a checkout transaction:

```text
1. verify inventory
2. create order
3. create order item
4. decrease inventory
5. create payment
6. commit
```

All steps should succeed together.

If one fails, none should survive.

Example structure:

```python
with conn.transaction():

    # create order

    # create order items

    # update inventory

    # create payment
```

Now deliberately raise:

```python
raise RuntimeError("Simulated payment failure")
```

after decreasing inventory.

Verify whether anything persisted.

## Learn

- atomicity
- consistency
- isolation
- durability
- commit
- rollback
- transaction state
- transaction context managers

### Experiments

Run:

```text
successful checkout
```

then:

```text
checkout failing before inventory change
```

then:

```text
checkout failing after inventory change
```

then:

```text
checkout failing after payment creation
```

In every case inspect the database afterwards.

---

# 14. Phase 4 — Concurrency

Now stop thinking about one Python program running alone.

The database exists specifically because many things can happen simultaneously.

Write an experiment that launches:

```python
ThreadPoolExecutor
```

or:

```python
ProcessPoolExecutor
```

with multiple workers.

Each worker should attempt to purchase the same product.

Start with:

```text
inventory = 100
workers   = 100
```

Then:

```text
inventory = 1
workers   = 20
```

---

# 15. Deliberately Create a Race Condition

Write an intentionally unsafe implementation:

```text
SELECT quantity_available

if quantity_available > 0:

    create order

    UPDATE inventory
    SET quantity_available = quantity_available - 1
```

Launch many checkouts simultaneously.

Determine whether you can produce:

```text
overselling
```

or inconsistent application behaviour.

The important learning step is not merely fixing it.

Before fixing it, explain exactly how this sequence can occur:

```text
Transaction A reads quantity = 1

Transaction B reads quantity = 1

Transaction A decides purchase is valid

Transaction B decides purchase is valid

Transaction A updates inventory

Transaction B updates inventory
```

---

# 16. Fix the Race Condition

Investigate several possible approaches.

## Approach A — Atomic conditional UPDATE

For example:

```sql
UPDATE inventory

SET quantity_available = quantity_available - 1

WHERE product_id = %s
  AND quantity_available > 0

RETURNING quantity_available;
```

If no row is returned, inventory was unavailable.

## Approach B — Explicit row locking

Investigate:

```sql
SELECT quantity_available

FROM inventory

WHERE product_id = %s

FOR UPDATE;
```

Compare the approaches.

Questions:

- Which transactions block?
- For how long?
- Which approach has the shorter critical section?
- Which is easier to reason about?
- Which gives better concurrency?

---

# 17. Phase 5 — MVCC

Study PostgreSQL's Multiversion Concurrency Control model.

Understand the conceptual model:

```text
ROW VERSION 1
     │
     │ UPDATE
     ▼
ROW VERSION 2
```

An UPDATE should not simply be imagined as modifying bytes in an existing row.

Think instead in terms of different row versions becoming visible to different transactions.

Investigate:

```text
transaction snapshots
visibility
transaction IDs
live tuples
dead tuples
```

Run two Python database connections simultaneously.

Connection A:

```text
BEGIN

SELECT row
```

Connection B:

```text
UPDATE row

COMMIT
```

Then query again from A.

Repeat under different isolation levels.

Record what A sees.

---

# 18. Phase 6 — Transaction Isolation

Study:

```text
READ COMMITTED

REPEATABLE READ

SERIALIZABLE
```

Build experiments rather than simply memorising definitions.

Create Python experiments for:

### Experiment A

Transaction A reads a value.

Transaction B modifies and commits the value.

Transaction A reads the value again.

### Experiment B

Transaction A calculates something from several rows.

Transaction B changes those rows.

Transaction A calculates again.

### Experiment C

Two transactions make decisions based on the same shared state.

Compare the results at different isolation levels.

Create a table:

| Experiment | Read Committed | Repeatable Read | Serializable |
|---|---|---|---|
| same row read twice | | | |
| concurrent update | | | |
| concurrent business rule | | | |
| blocking | | | |
| serialization error | | | |

Fill this from your observations rather than copying definitions.

---

# 19. Phase 7 — Locks

Learn to inspect PostgreSQL while transactions are running.

Study:

```text
pg_stat_activity

pg_locks
```

Create a Python monitoring script that displays:

```text
PID

transaction state

query

query start time

wait event

wait event type
```

Then deliberately hold a transaction open.

From another process, execute a conflicting UPDATE.

Observe the blocked session.

The goal is to connect:

```text
APPLICATION BEHAVIOUR
        │
        ▼
POSTGRESQL SESSION
        │
        ▼
TRANSACTION
        │
        ▼
LOCK
        │
        ▼
BLOCKING
```

---

# 20. Phase 8 — Deadlocks

Deliberately construct:

```text
Transaction A
    lock product 1
    then product 2

Transaction B
    lock product 2
    then product 1
```

Run both simultaneously.

Observe PostgreSQL detecting the deadlock.

Then fix the application by using consistent lock ordering:

```text
always acquire product locks
in ascending product_id order
```

Understand:

> Deadlocks cannot always be eliminated completely, so applications should also understand how to handle transaction failures.

Add retry logic later.

---

# 21. Phase 9 — Indexing

Generate a larger dataset.

Target approximately:

```text
100,000 customers

100,000 products

1,000,000 orders

several million order_items
```

Start smaller if necessary.

Write the generator in Python.

Do not optimise the generator prematurely.

---

# 22. Query Without an Index

Try:

```sql
SELECT *

FROM orders

WHERE customer_id = 12345;
```

Inspect:

```sql
EXPLAIN ANALYZE
SELECT ...
```

Record:

```text
execution time
scan type
estimated rows
actual rows
```

Then create:

```sql
CREATE INDEX idx_orders_customer
ON orders(customer_id);
```

Repeat the experiment.

---

# 23. Composite Index Exercise

Suppose the application frequently executes:

```sql
SELECT order_id,
       status,
       created_at

FROM orders

WHERE customer_id = %s

ORDER BY created_at DESC

LIMIT 20;
```

Experiment with:

```sql
(customer_id)
```

versus:

```sql
(customer_id, created_at)
```

versus:

```sql
(customer_id, created_at DESC)
```

Understand why index column order matters.

---

# 24. Learn to Read Query Plans

Become comfortable recognising:

```text
Seq Scan

Index Scan

Index Only Scan

Bitmap Index Scan

Bitmap Heap Scan

Nested Loop

Hash Join

Merge Join

Sort

Aggregate

HashAggregate
```

The main questions should always be:

```text
What did PostgreSQL think would happen?

What actually happened?

Why did it choose this plan?
```

Pay particular attention to:

```text
estimated rows

versus

actual rows
```

Large discrepancies often provide useful clues about statistics or data distribution.

---

# 25. EXPLAIN Progression

Use increasingly detailed analysis:

```sql
EXPLAIN
SELECT ...
```

then:

```sql
EXPLAIN ANALYZE
SELECT ...
```

then:

```sql
EXPLAIN (ANALYZE, BUFFERS)
SELECT ...
```

Learn the difference between:

```text
planning
```

and:

```text
execution
```

---

# 26. Phase 10 — Statistics

Investigate:

```sql
ANALYZE orders;
```

Then inspect query plans.

Create deliberately skewed data.

For example:

```text
status = 'COMPLETE'     98%
status = 'FAILED'        1%
status = 'PROCESSING'    1%
```

Query different values.

Ask:

- should PostgreSQL use an index?
- does selectivity matter?
- how does PostgreSQL estimate row counts?
- why might the same index help one query but not another?

---

# 27. Phase 11 — VACUUM and Dead Tuples

Create:

```text
100,000 rows
```

Then repeatedly:

```text
UPDATE
UPDATE
UPDATE
UPDATE
```

Inspect PostgreSQL statistics.

Study:

```text
n_live_tup

n_dead_tup

last_vacuum

last_autovacuum

last_analyze
```

using:

```text
pg_stat_user_tables
```

Understand the relationship:

```text
MVCC
  │
  ▼
multiple tuple versions
  │
  ▼
obsolete tuples
  │
  ▼
VACUUM
```

---

# 28. Autovacuum

Do not treat autovacuum as an obscure DBA topic.

Understand:

```text
why it exists

when it activates

what it cleans

what it does not do

why long-running transactions matter

why transaction ID management matters
```

Perform experiments where lots of rows are updated and deleted.

Observe autovacuum behaviour.

---

# 29. Phase 12 — Connection Management

Until now you can create connections explicitly.

Now investigate why applications do not generally establish a completely new database connection for every query.

Study:

```text
connection creation cost

maximum connections

connection pools

idle connections

idle transactions
```

Introduce:

```text
psycopg_pool
```

Compare:

```text
new connection per operation
```

against:

```text
connection pool
```

under concurrent load.

---

# 30. Important Python Transaction Behaviour

Spend time understanding exactly what Psycopg does with:

```python
with psycopg.connect(...) as conn:
```

and:

```python
with conn.transaction():
```

Experiment with:

```text
normal completion

exception

explicit rollback

nested transaction

savepoint
```

Never allow transaction management to become "magic".

You should always know:

```text
Is a transaction open right now?

Who will commit it?

Who will roll it back?
```

---

# 31. Phase 13 — Idempotency

Imagine the client sends:

```text
POST /payment
```

The payment succeeds.

The network connection fails before the client receives the response.

The client retries.

Potential result:

```text
payment processed twice
```

Design a mechanism such as:

```text
idempotency_key
```

with a unique constraint.

Test the behaviour using Python.

This introduces an important OLTP principle:

> Transaction correctness extends beyond SQL syntax into application protocol design.

---

# 32. Phase 14 — Retry Logic

Deliberately generate:

```text
deadlocks

serialization failures
```

Then implement controlled retry logic in Python.

Conceptually:

```python
for attempt in range(max_attempts):

    try:
        perform_transaction()
        break

    except retryable_database_error:
        backoff()
```

Do not retry every database exception.

Understand which failures represent:

```text
temporary transaction conflict
```

versus:

```text
actual invalid application behaviour
```

---

# 33. Phase 15 — Load Testing

Create a Python load generator.

For example:

```text
50 concurrent workers

each performs:
    customer lookup
    inventory lookup
    order creation
    inventory decrement
    payment creation
```

Measure:

```text
transactions / second

average latency

median latency

p95 latency

p99 latency

error rate
```

You do not initially need a dedicated benchmarking framework.

Python can collect these measurements.

---

# 34. Observe PostgreSQL While Load Testing

While the workload runs, inspect:

```text
pg_stat_activity

pg_stat_database

pg_stat_user_tables

pg_stat_user_indexes

pg_locks
```

Later enable and study:

```text
pg_stat_statements
```

Try answering:

```text
What queries consume the most total time?

What queries execute most frequently?

Which tables receive the most writes?

Which indexes are used?

Are transactions waiting?

Are connections accumulating?
```

---

# 35. Phase 16 — Bad Database Experiments

Now intentionally make the system worse.

These experiments are particularly valuable.

## Experiment 1

Remove an important index.

Measure the effect.

## Experiment 2

Add many unnecessary indexes.

Measure INSERT performance.

## Experiment 3

Hold transactions open for a long time.

Observe consequences.

## Experiment 4

Perform unnecessary queries inside a transaction.

Measure how long locks are held.

## Experiment 5

Create a poor composite index.

Compare its query plan.

## Experiment 6

Generate highly skewed data.

Examine planner estimates.

## Experiment 7

Run large UPDATE operations.

Observe dead tuples.

## Experiment 8

Create excessive database connections.

Observe system behaviour.

---

# 36. Phase 17 — Move to AWS RDS

Only move to RDS once the local PostgreSQL experiments make sense.

Create an inexpensive PostgreSQL RDS instance intended only for learning.

The architecture becomes:

```text
Local Python
     │
     │ PostgreSQL protocol
     ▼
AWS networking
     │
     ▼
Security Group
     │
     ▼
RDS PostgreSQL
```

Change:

```text
DB_HOST
DB_PORT
DB_NAME
DB_USER
DB_PASSWORD
```

Your Python application should otherwise require little or no modification.

---

# 37. RDS Topics to Learn

Study approximately in this order:

## Connectivity

```text
RDS endpoint

port

DNS

security groups

VPC

subnets

public accessibility

SSL
```

## Configuration

```text
parameter groups

instance classes

storage

database version
```

## Availability

```text
availability zones

Multi-AZ

failover
```

## Recovery

```text
automated backups

snapshots

point-in-time recovery
```

## Scaling

```text
instance resizing

storage scaling

read replicas
```

## Monitoring

```text
CloudWatch

database connections

CPU

storage

IOPS

latency

logs
```

---

# 38. RDS Experiment — Local Versus Cloud

Run exactly the same Python workload against:

```text
local PostgreSQL
```

and:

```text
RDS PostgreSQL
```

Compare latency.

Ask:

- why is an individual query slower?
- what role does network latency play?
- why are excessive application/database round trips undesirable?
- why should transactions avoid unnecessary communication?

This is an important distributed-system lesson.

---

# 39. RDS Backup Experiment

Create some data.

Take a snapshot.

Modify or remove the data.

Restore the snapshot into another database instance.

Verify the restored state.

Then understand the difference between:

```text
snapshot

automated backup

point-in-time recovery
```

---

# 40. RDS Monitoring Exercise

Run the Python load generator against RDS.

Observe:

```text
CPU utilisation

connections

read/write IOPS

disk queue

storage

network

database activity
```

Correlate:

```text
Python workload
```

with:

```text
database behaviour
```

with:

```text
AWS infrastructure metrics
```

---

# 41. Phase 18 — Production-Style Checkout

By this point the checkout flow should evolve into something resembling:

```text
request
   │
   ▼
validate input
   │
   ▼
acquire database connection
   │
   ▼
BEGIN
   │
   ├── validate customer
   │
   ├── atomically reserve inventory
   │
   ├── create order
   │
   ├── create order lines
   │
   ├── record payment state
   │
   ▼
COMMIT
   │
   ▼
return result
```

Add:

```text
idempotency

retry handling

logging

timing

appropriate constraints
```

Then load test it.

---

# 42. Suggested Course Schedule

A comfortable programme is approximately eight weeks.

## Week 1 — PostgreSQL + Python

Study:

```text
PostgreSQL setup
Psycopg
DDL
DML
constraints
basic schema design
```

Build:

```text
customers
products
inventory
orders
```

---

## Week 2 — OLTP + Transactions

Study:

```text
OLTP
normalisation
ACID
transactions
commit
rollback
```

Build:

```text
checkout transaction
```

Break:

```text
checkout halfway through
```

---

## Week 3 — Concurrency

Study:

```text
concurrent transactions
race conditions
MVCC
row locking
```

Build:

```text
concurrent checkout simulator
```

Break:

```text
last-item purchase
```

---

## Week 4 — Isolation + Deadlocks

Study:

```text
READ COMMITTED
REPEATABLE READ
SERIALIZABLE
locks
deadlocks
```

Build:

```text
isolation experiments
deadlock experiment
transaction retries
```

---

## Week 5 — Indexes + Query Planner

Study:

```text
B-tree indexes
composite indexes
selectivity
EXPLAIN
EXPLAIN ANALYZE
join algorithms
```

Generate:

```text
1M+ orders
```

Optimise realistic queries.

---

## Week 6 — PostgreSQL Internals

Study:

```text
statistics
MVCC tuple lifecycle
VACUUM
autovacuum
dead tuples
pg_stat_*
```

Create deliberately unhealthy tables and inspect them.

---

## Week 7 — Application Engineering

Study:

```text
connection pools
idempotency
retry logic
load testing
observability
```

Build:

```text
more robust checkout service
```

---

## Week 8 — AWS RDS

Study:

```text
RDS networking
configuration
monitoring
backups
recovery
availability
```

Run the same experiments against RDS.

---

# 43. Optional Advanced Modules

Once the main course is complete, investigate:

## Partitioning

Useful for understanding:

```text
large tables
partition pruning
maintenance boundaries
```

Do not study partitioning too early.

---

## PostgreSQL JSONB

Investigate when semi-structured information belongs in:

```text
JSONB
```

and when relational columns are preferable.

---

## Stored Functions

Learn:

```text
PL/pgSQL
```

but resist moving application logic into the database without understanding the trade-offs.

---

## Async Python

Rewrite selected workloads using:

```text
asyncio
```

and Psycopg async connections.

Compare async concurrency against threads/processes.

---

## RDS Proxy

Study connection management in environments where applications may create many short-lived database connections.

---

## Read Replicas

Experiment with:

```text
writes → primary

reads → replica
```

Then investigate:

```text
replication lag
```

and why reading your own immediately committed write from a replica may require careful design.

---

# 44. What Not to Prioritise Initially

Do not begin by spending significant time on:

```text
ORMs

GUI tools

stored procedures

partitioning

Kubernetes

Aurora

microservices

complex Terraform

advanced AWS networking

advanced replication
```

They can all be valuable.

They are not prerequisites for understanding OLTP.

The priority should remain:

```text
transactions
+
concurrency
+
data integrity
+
query performance
+
database internals
```

---

# 45. Recommended Supplementary Materials

Use documentation as a companion to experiments rather than attempting to read everything from beginning to end.

## PostgreSQL official documentation

Prioritise these areas:

### Concurrency Control

Read alongside the concurrency modules.

Topics:

```text
MVCC
transaction isolation
explicit locking
deadlocks
serialization failures
```

This is one of the most important sections of the PostgreSQL documentation for this course.

### Performance Tips / EXPLAIN

Read alongside the indexing modules.

Topics:

```text
query plans
planner costs
row estimates
EXPLAIN
EXPLAIN ANALYZE
```

### Routine Vacuuming

Read alongside the MVCC/VACUUM module.

Topics:

```text
VACUUM
autovacuum
statistics
dead tuples
transaction ID management
```

### Indexes

Study:

```text
B-tree indexes
multicolumn indexes
partial indexes
index-only scans
expression indexes
```

---

## Psycopg 3 Documentation

Prioritise:

```text
basic usage

parameter binding

transaction management

connection management

connection pools
```

Pay particular attention to transaction behaviour because Python database drivers can create transactions implicitly.

---

## AWS Documentation

When reaching the RDS stage, use the official documentation for:

```text
Amazon RDS for PostgreSQL

RDS connectivity

VPC/security groups

backups

point-in-time restore

parameter groups

monitoring

Multi-AZ

read replicas
```

Avoid trying to learn the whole AWS RDS manual.

Use documentation to answer questions generated by your experiments.

---

# 46. Optional Books

Some useful deeper references are:

## Designing Data-Intensive Applications — Martin Kleppmann

Particularly useful for:

```text
transactions
replication
consistency
distributed systems
storage
```

This is broader than PostgreSQL and provides conceptual context.

---

## PostgreSQL: Up and Running

Useful as a PostgreSQL-oriented practical reference.

---

## Database Internals — Alex Petrov

Useful after the fundamentals are established.

Topics include:

```text
storage engines
B-trees
transactions
distributed database concepts
```

It is better treated as an advanced supplement than an introductory text.

---

# 47. Keep a Database Engineering Notebook

Maintain:

```text
notes/
```

with documents such as:

```text
01_oltp.md

02_transactions.md

03_mvcc.md

04_isolation.md

05_locks.md

06_indexes.md

07_query_planner.md

08_vacuum.md

09_rds.md
```

Do not simply copy definitions.

Use a format such as:

```markdown
# MVCC

## My current understanding

...

## Prediction

...

## Experiment

...

## Result

...

## Why this happened

...

## What surprised me

...

## Production implication

...
```

This converts experimentation into retained understanding.

---

# 48. Maintain an Experiment Log

For every experiment record:

```text
QUESTION

What am I investigating?

PREDICTION

What do I think PostgreSQL will do?

SETUP

What tables/data/connections are required?

EXPERIMENT

What did I execute?

OBSERVATION

What actually happened?

EXPLANATION

Why?

PRODUCTION CONSEQUENCE

Why should an engineer care?
```

Example:

```text
QUESTION

What happens if two transactions update the same inventory row?

PREDICTION

The second transaction will wait.

EXPERIMENT

Connection A updates product 10 without committing.

Connection B attempts to update product 10.

OBSERVATION

Connection B waits.

EXPLANATION

Connection A holds a row-level lock required by B.

PRODUCTION CONSEQUENCE

Long transactions can increase request latency and reduce throughput.
```

---

# 49. Milestone Projects

Use five milestone exercises to test understanding.

## Milestone 1 — Reliable Checkout

Requirements:

```text
transactional checkout

database constraints

rollback on failure
```

---

## Milestone 2 — Concurrent Checkout

Requirements:

```text
100 concurrent customers

no negative inventory

no overselling

no inconsistent orders
```

---

## Milestone 3 — Performance

Requirements:

```text
1M+ orders

realistic indexes

documented EXPLAIN ANALYZE results

before/after optimisation comparison
```

---

## Milestone 4 — Production Behaviour

Requirements:

```text
connection pool

deadlock/serialization retry

idempotency

metrics

load generator
```

---

## Milestone 5 — AWS RDS

Requirements:

```text
same application deployed against RDS

secure connection

monitoring

backup/restore exercise

performance comparison with local PostgreSQL
```

---

# 50. Final Knowledge Test

At the end of the course, try explaining all of the following without notes.

### OLTP

Why are OLTP workloads different from warehouse workloads?

### Transactions

Why does checkout require a transaction?

### Atomicity

What happens if payment creation fails halfway through checkout?

### MVCC

Why can PostgreSQL readers often continue while another transaction writes?

### Isolation

What changes between READ COMMITTED and REPEATABLE READ?

### Locks

What causes one transaction to block another?

### Deadlocks

How can two individually valid transactions deadlock?

### Constraints

Why should some integrity rules be enforced by PostgreSQL instead of Python?

### Indexes

Why can an index improve SELECT performance but reduce write throughput?

### Composite indexes

Why does column ordering matter?

### Query planner

What is the difference between estimated and actual rows?

### Statistics

How does PostgreSQL decide which execution plan is likely to be cheapest?

### VACUUM

Why does PostgreSQL need VACUUM?

### Connections

Why might hundreds of application connections become problematic?

### RDS

What does RDS manage that PostgreSQL itself does not?

### Multi-AZ

What problem is Multi-AZ intended to solve?

### Read replicas

Why are read replicas conceptually different from Multi-AZ failover?

If these can be explained clearly and demonstrated experimentally, the course has achieved its purpose.

---

# 51. Core Mental Model

The most important relationships to retain are:

```text
                        OLTP
                          │
             ┌────────────┴────────────┐
             │                         │
        CORRECTNESS                PERFORMANCE
             │                         │
      ┌──────┴──────┐           ┌──────┴──────┐
      │             │           │             │
 constraints   transactions   indexes       planner
                    │                         │
                    │                     statistics
                    │
                 isolation
                    │
                   MVCC
                    │
            ┌───────┴───────┐
            │               │
          locks         row versions
            │               │
        blocking         dead tuples
            │               │
        deadlocks          VACUUM
```

Then place RDS around PostgreSQL:

```text
              AWS RDS
┌──────────────────────────────────────┐
│                                      │
│ networking                           │
│ monitoring                           │
│ backups                              │
│ failover                             │
│ storage                              │
│ infrastructure                       │
│                                      │
│        ┌───────────────────┐         │
│        │    PostgreSQL     │         │
│        │                   │         │
│        │ SQL               │         │
│        │ transactions      │         │
│        │ MVCC              │         │
│        │ indexes           │         │
│        │ planner           │         │
│        │ VACUUM            │         │
│        └───────────────────┘         │
│                                      │
└──────────────────────────────────────┘
```

This distinction is fundamental.

RDS should not replace learning PostgreSQL.

RDS should provide the environment in which your PostgreSQL knowledge is eventually operated.

---

# 52. Recommended Learning Ratio

A useful target is:

```text
60% experiments and coding

25% documentation / reading

15% notes and explanation
```

When reading about a PostgreSQL concept, try to create an experiment demonstrating it.

When encountering strange PostgreSQL behaviour, investigate it before simply fixing the code.

The most valuable question throughout the course is:

> What exactly is PostgreSQL doing here, and why?

That question should drive the project.