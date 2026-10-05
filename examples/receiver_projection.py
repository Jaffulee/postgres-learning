"""Module 05: an atomic receiver audit trail and version-guarded projection."""
from datetime import datetime, timezone
import uuid

from psycopg.types.json import Jsonb

from live_lab.db import connect
from live_lab.events import validate


def setup(conn):
    with conn.transaction():
        conn.execute("""CREATE TABLE IF NOT EXISTS course.receiver_audit (
            source text NOT NULL, event_key text NOT NULL, envelope jsonb NOT NULL,
            PRIMARY KEY (source,event_key))""")
        conn.execute("""CREATE TABLE IF NOT EXISTS course.receiver_state (
            source text NOT NULL, entity_id text NOT NULL, version bigint NOT NULL,
            payload jsonb NOT NULL, PRIMARY KEY (source,entity_id))""")


def receive(conn, event):
    timestamp = validate(event)
    envelope = {**event, "occurred_at": timestamp.astimezone(timezone.utc).isoformat()}
    with conn.transaction():
        inserted = conn.execute("""INSERT INTO course.receiver_audit VALUES (%s,%s,%s)
            ON CONFLICT DO NOTHING RETURNING event_key""",
            (event['source'], event['event_key'], Jsonb(envelope))).fetchone()
        if inserted is None:
            identical = conn.execute("""SELECT envelope=%s FROM course.receiver_audit
                WHERE source=%s AND event_key=%s""",
                (Jsonb(envelope), event['source'], event['event_key'])).fetchone()[0]
            if not identical:
                raise ValueError("event key reused with different content")
            return False, False
        updated = conn.execute("""INSERT INTO course.receiver_state VALUES (%s,%s,%s,%s)
            ON CONFLICT (source,entity_id) DO UPDATE
            SET version=excluded.version,payload=excluded.payload
            WHERE excluded.version > course.receiver_state.version
            RETURNING version""", (event['source'], event['entity_id'],
                event['version'], Jsonb(event['payload']))).fetchone()
        return True, updated is not None


def demonstrate(url=None):
    identity = uuid.uuid4().hex
    latest = {"source": "receiver-example", "event_key": identity + '-2',
              "entity_id": identity, "version": 2,
              "occurred_at": datetime.now(timezone.utc).isoformat(),
              "payload": {"status": "paid"}}
    late = {**latest, "event_key": identity + '-1', "version": 1,
            "payload": {"status": "created"}}
    with connect(url) as conn:
        conn.autocommit = True
        setup(conn)
        assert receive(conn, latest) == (True, True)
        assert receive(conn, late) == (True, False)
        assert receive(conn, latest) == (False, False)
        try:
            receive(conn, {**latest, "payload": {"status": "conflict"}})
        except ValueError:
            print("conflicting replay rejected")
        else:
            raise AssertionError("conflicting replay accepted")
        receipts = conn.execute("SELECT count(*) FROM course.receiver_audit WHERE envelope->>'entity_id'=%s",
                                (identity,)).fetchone()[0]
        version = conn.execute("SELECT version FROM course.receiver_state WHERE source=%s AND entity_id=%s",
                               (latest['source'], identity)).fetchone()[0]
        assert (receipts, version) == (2, 2)
        print(f"audit rows: {receipts}; current version: {version}")
        return receipts, version


if __name__ == "__main__":
    demonstrate()
