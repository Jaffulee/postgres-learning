# 02 - Construct SQL safely in Python

[Previous](../01-model/README.md) | [Index](../INDEX.md) | [Next](../03-ingestion/README.md)

Prerequisite: module 01. This directly addresses Lambdas that assemble SQL strings.
Predict what happens to a customer name containing an apostrophe in an f-string SQL.

Run `python examples/safe_sql.py`. The [example](../../examples/safe_sql.py)
inserts an event whose entity ID looks like SQL,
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

Break: in the final `select_entity(conn, "events", entity)` call, change `events`
to `receipts`, leaving the allowlist unchanged. Expect `ValueError: table is not
allowed` before that SELECT executes; the preceding ingestion still commits.
Try an apostrophe, Unicode text, empty list and SQL-looking
value. Fix the allowlist only when the application is authorised to access the table.

Optional takeover extension (requires your own authorised application): inventory
five SQL-building call sites. Mark input origin,
identifier/value boundary, transaction ownership, expected row count and error
handling. Rewrite one at a time with parameter binding and regression tests.
Audit `search_path`, qualified names and least-privilege roles as well.

Complete when you can preserve dynamic SQL functionality without interpolating
values. Read [parameters](https://www.psycopg.org/psycopg3/docs/basic/params.html)
and [composition](https://www.psycopg.org/psycopg3/docs/api/sql.html).

## Questions and expected answers

Read `select_entity` in [safe_sql.py](../../examples/safe_sql.py): the table uses
`Identifier`, while the entity uses a separate bound parameter. See the
[script guide](../../docs/script-guide.md) for output and the
[answer sheet](../../docs/answers.md) for all checkpoints.

**Question:** What goes wrong with interpolating `O'Reilly`, and why is `%s` safe?

**Expected answer:** Interpolation places the apostrophe into SQL syntax, potentially
ending the string literal or changing the statement. An unquoted `%s` placeholder
and separate value sequence let the driver send the entire name as data. SQL-looking
text and Unicode remain values; manually escaping each input is unnecessary.

**Question:** Why are both `Identifier` and an allowlist needed for table choices?

**Expected answer:** A value placeholder cannot stand for a table name. `Identifier`
quotes names correctly; the allowlist decides which tables this function may read.
Correct quoting alone would still let a caller choose an unintended existing table.
The `receipts` failure is fixed by choosing an allowed table, not removing the check.

**Question:** How should a dynamic list, including an empty list, be passed?

**Expected answer:** Bind the Python list to `column = ANY(%s)` in a suitable typed
query. An empty list matches no rows. Do not interpolate a comma-separated list
or emit `IN ()`, which is invalid SQL. This is an extension to the example's
single-entity query; the bundled script does not already exercise list queries.
