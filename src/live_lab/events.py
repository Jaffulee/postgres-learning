from datetime import datetime
import json

from psycopg.types.json import Jsonb


def validate_json(value):
    """Reject values PostgreSQL UTF-8 text/JSONB cannot represent."""
    try:
        json.dumps(value, allow_nan=False, ensure_ascii=False).encode("utf-8")
        def check(item):
            if isinstance(item, str) and "\x00" in item:
                raise ValueError("JSON strings cannot contain NUL")
            if isinstance(item, dict):
                for key, child in item.items():
                    if not isinstance(key, str):
                        raise ValueError("JSON object keys must be strings")
                    check(key)
                    check(child)
            elif isinstance(item, (list, tuple)):
                for child in item:
                    check(child)
        check(value)
    except (TypeError, UnicodeError, RecursionError) as exc:
        raise ValueError("expected representable UTF-8 JSON") from exc


def validate(event):
    if not isinstance(event, dict):
        raise ValueError("event must be an object")
    validate_json(event)
    if set(event) != {"source", "event_key", "entity_id", "version", "occurred_at", "payload"}:
        raise ValueError("expected source, event_key, entity_id, version, occurred_at, payload")
    for field in ("source", "event_key", "entity_id"):
        if not isinstance(event[field], str) or not 1 <= len(event[field]) <= 200:
            raise ValueError(f"invalid {field}")
    if type(event["version"]) is not int or not 0 < event["version"] < 2**63:
        raise ValueError("version must be a positive bigint")
    if not isinstance(event["payload"], dict):
        raise ValueError("payload must be an object")
    if not isinstance(event["occurred_at"], str):
        raise ValueError("occurred_at must be an ISO timestamp")
    timestamp = datetime.fromisoformat(event["occurred_at"].replace("Z", "+00:00"))
    if timestamp.tzinfo is None:
        raise ValueError("occurred_at needs a timezone")
    return timestamp


def ingest(conn, event):
    timestamp = validate(event)
    values = (event["source"], event["event_key"], event["entity_id"],
              event["version"], timestamp, Jsonb(event["payload"]))
    with conn.transaction():
        row = conn.execute("""
            INSERT INTO course.events (source,event_key,entity_id,version,occurred_at,payload)
            VALUES (%s,%s,%s,%s,%s,%s)
            ON CONFLICT (source,event_key) DO NOTHING RETURNING id
        """, values).fetchone()
        if row is None:
            old = conn.execute("""SELECT id,
                entity_id=%s AND version=%s AND occurred_at=%s AND payload=%s AS identical
                FROM course.events WHERE source=%s AND event_key=%s""",
                (event["entity_id"], event["version"], timestamp, Jsonb(event["payload"]),
                 event["source"], event["event_key"])).fetchone()
            if not old[1]:
                raise ValueError("idempotency key reused with different content")
            return old[0], False
        event_id = row[0]
        conn.execute("""INSERT INTO course.current_state
            (source,entity_id,version,event_id,payload) VALUES (%s,%s,%s,%s,%s)
            ON CONFLICT (source,entity_id) DO UPDATE
            SET version=excluded.version,event_id=excluded.event_id,payload=excluded.payload
            WHERE excluded.version > course.current_state.version""",
            (event["source"], event["entity_id"], event["version"], event_id, Jsonb(event["payload"])))
        conn.execute("INSERT INTO course.outbox (event_id) VALUES (%s)", (event_id,))
        return event_id, True
