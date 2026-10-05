"""Commit a receipt, then deliberately leave a lease unacknowledged.

Run only against a configured scratch lab database with a normal receiver running.
"""
import json
import os
import urllib.request

from live_lab.db import connect
from live_lab.worker import claim


def main():
    with connect() as conn:
        job = claim(conn)
    if job is None:
        print("No claimable row; push one event with workers stopped first.")
        return
    request = urllib.request.Request(
        os.environ.get("DELIVERY_URL", "http://127.0.0.1:8001/receive"),
        data=json.dumps(job[4]).encode(), method="POST",
        headers={"Content-Type": "application/json",
                 "Idempotency-Key": f"event-{job[1]}"})
    with urllib.request.urlopen(request, timeout=5) as response:
        response.read()
    print(json.dumps({"outbox_id": job[0], "event_id": job[1],
                      "receipt_committed": True, "acknowledged": False}))
    # Deliberately omit finish(): this is the crash boundary being demonstrated.


if __name__ == "__main__":
    main()
