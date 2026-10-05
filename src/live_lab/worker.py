import json
import os
import time
import urllib.error
import urllib.request
import uuid

from live_lab.db import connect


def claim(conn):
    token = uuid.uuid4()
    with conn.transaction():
        row = conn.execute("""WITH picked AS (
            SELECT id FROM course.outbox WHERE status='pending'
              AND available_at <= clock_timestamp()
              AND (lease_until IS NULL OR lease_until < clock_timestamp())
            ORDER BY available_at,id FOR UPDATE SKIP LOCKED LIMIT 1
        ) UPDATE course.outbox o SET lease_token=%s,
            lease_until=clock_timestamp()+interval '30 seconds', attempts=attempts+1
          FROM picked WHERE o.id=picked.id RETURNING o.id,o.event_id,o.attempts""",
          (token,)).fetchone()
        if not row:
            return None
        envelope = conn.execute("""SELECT source,event_key,entity_id,version,occurred_at,payload
            FROM course.events WHERE id=%s""", (row[1],)).fetchone()
        payload = dict(zip(("source", "event_key", "entity_id", "version", "occurred_at", "payload"), envelope))
        payload["occurred_at"] = payload["occurred_at"].isoformat()
        return (*row, token, payload)


def finish(conn, job, error=None):
    job_id, _, attempts, token, _ = job
    status = 'delivered' if error is None else ('dead' if attempts >= 5 else 'pending')
    with conn.transaction():
        result = conn.execute("""UPDATE course.outbox SET status=%s,lease_token=NULL,
            lease_until=NULL,last_error=%s,
            available_at=clock_timestamp()+(%s * interval '1 second'),
            delivered_at=CASE WHEN %s='delivered' THEN clock_timestamp() ELSE NULL END
            WHERE id=%s AND lease_token=%s""",
            (status, error, min(60, 2**min(attempts, 6)), status, job_id, token))
        return result.rowcount == 1


def deliver_once(conn):
    job = claim(conn)
    if job is None:
        return False
    error = None
    request = urllib.request.Request(os.environ.get("DELIVERY_URL", "http://127.0.0.1:8001/receive"),
        data=json.dumps(job[4]).encode(), method="POST",
        headers={"Content-Type": "application/json", "Idempotency-Key": f"event-{job[1]}"})
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            if not 200 <= response.status < 300:
                error = f"HTTP {response.status}"
    except urllib.error.HTTPError as exc:
        error = f"HTTP {exc.code}"
        exc.close()
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        error = type(exc).__name__  # Never persist URLs/credentials or arbitrary remote bodies.
    acknowledged = finish(conn, job, error)
    print(json.dumps({"outbox_id": job[0], "attempt": job[2], "error": error,
                      "acknowledged": acknowledged}))
    return True


def run(once=False):
    with connect() as conn:
        while True:
            worked = deliver_once(conn)
            if once:
                return
            if not worked:
                time.sleep(0.25)
