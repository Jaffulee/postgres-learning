from datetime import datetime, timezone
import uuid

from psycopg import sql

from live_lab.db import connect
from live_lab.events import ingest


def select_entity(conn, table, entity_id):
    if table not in {"events", "current_state"}:
        raise ValueError("table is not allowed")
    query = sql.SQL("SELECT entity_id FROM {} WHERE entity_id=%s").format(
        sql.Identifier("course", table))
    return conn.execute(query, (entity_id,)).fetchall()


if __name__ == "__main__":
    entity = "O'Reilly; DROP TABLE course.events; -- " + uuid.uuid4().hex
    event = {"source": "safe-sql", "event_key": uuid.uuid4().hex,
             "entity_id": entity, "version": 1,
             "occurred_at": datetime.now(timezone.utc).isoformat(), "payload": {}}
    with connect() as conn:
        print(ingest(conn, event))
        print(ingest(conn, event))
        print(select_entity(conn, "events", entity))
