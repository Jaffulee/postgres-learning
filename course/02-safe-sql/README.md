# 02 - Construct SQL safely in Python

[Previous](../01-model/README.md) | [Index](../INDEX.md) | [Next](../03-ingestion/README.md)

Prerequisite: module 01. This directly addresses Lambdas that assemble SQL strings.
Predict what happens to a customer name containing an apostrophe in an f-string SQL.

Run `python examples/safe_sql.py`. It inserts an event whose entity ID looks like SQL,
then queries that ID as a value. Expect one row, intact tables and a correct replay.
Read the code before running; no destructive injection is executed.

```python
# Values: placeholders, unquoted. Pass a separate sequence to execute.
conn.execute("SELECT id FROM course.events WHERE entity_id=%s", (entity_id,))
# Never: f"... WHERE entity_id='{entity_id}'" or string % interpolation.
```

Placeholders cannot represent tables, columns, keywords or ORDER BY direction.
For identifiers, compose a fixed SQL template using `psycopg.sql.Identifier` and
an allowlist. Quoting prevents syntax injection; an allowlist also enforces which
objects the caller may choose. For dynamic lists use `= ANY(%s)` with a Python list,
or carefully generated placeholders. Do not manually escape quotes.

Break: change the allowed table name in the example to `receipts`; expect rejection
before SQL execution. Try an apostrophe, Unicode text, empty list and SQL-looking
value. Fix the allowlist only when the application is authorised to access the table.

Optional takeover extension (requires your own authorised application): inventory
five SQL-building call sites. Mark input origin,
identifier/value boundary, transaction ownership, expected row count and error
handling. Rewrite one at a time with parameter binding and regression tests.
Audit `search_path`, qualified names and least-privilege roles as well.

Complete when you can preserve dynamic SQL functionality without interpolating
values. Read [parameters](https://www.psycopg.org/psycopg3/docs/basic/params.html)
and [composition](https://www.psycopg.org/psycopg3/docs/api/sql.html).
