from datetime import datetime, timezone
import uuid

from live_lab.db import connect
from live_lab.events import ingest


if __name__ == "__main__":
    prefix = uuid.uuid4().hex
    event = {"source": "ingestion-lab", "event_key": prefix + "-2",
             "entity_id": prefix, "version": 2,
             "occurred_at": datetime.now(timezone.utc).isoformat(), "payload": {"status": "paid"}}
    with connect() as conn:
        print("new", ingest(conn, event))
        print("duplicate", ingest(conn, event))
        print("late", ingest(conn, {**event, "event_key": prefix + "-1", "version": 1}))
        try:
            ingest(conn, {**event, "payload": {"status": "different"}})
        except ValueError as exc:
            print("conflict", exc)
        try:
            with conn.transaction():
                ingest(conn, {**event, "event_key": prefix + "-3", "version": 3})
                raise RuntimeError("injected before commit")
        except RuntimeError:
            pass
        print("counts", conn.execute("""SELECT count(*),count(o.id) FROM course.events e
            LEFT JOIN course.outbox o ON o.event_id=e.id WHERE e.entity_id=%s""", (prefix,)).fetchone())
        print("version", conn.execute("SELECT version FROM course.current_state WHERE entity_id=%s", (prefix,)).fetchone())
