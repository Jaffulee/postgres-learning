import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
import time
import urllib.request
import uuid

from live_lab.db import connect


def positive(value):
    number = int(value)
    if number <= 0:
        raise argparse.ArgumentTypeError("must be positive")
    return number


def main():
    parser = argparse.ArgumentParser(description="Run from the repository root; see course/INDEX.md")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init", help="create missing baseline schema objects; preserve data")
    sql = commands.add_parser("sql", help="execute a SQL file and print its result sets")
    sql.add_argument("file", type=Path)
    server = commands.add_parser("serve", help="run a localhost ingestion API or receiver")
    server.add_argument("mode", choices=["ingest", "receiver"])
    server.add_argument("--port", type=positive)
    server.add_argument("--fault", choices=["none", "500", "timeout"], default="none")
    worker = commands.add_parser("worker", help="claim and deliver outbox events")
    worker.add_argument("--once", action="store_true", help="attempt at most one claim, then exit")
    push = commands.add_parser("push", help="send synthetic events and identical retries")
    push.add_argument("--count", type=positive, default=100)
    push.add_argument("--rate", type=positive, default=20)
    push.add_argument("--duplicate-every", type=positive, default=10)
    push.add_argument("--url", default="http://127.0.0.1:8000/events")
    generate = commands.add_parser("generate", help="append measurements with bounded COPY batches; no deliveries")
    generate.add_argument("--rows", type=positive, default=10000)
    generate.add_argument("--batch", type=positive, default=1000)
    args = parser.parse_args()
    if args.command == "serve":
        from live_lab.server import serve
        serve(args.mode, args.port or (8000 if args.mode == "ingest" else 8001), args.fault)
    elif args.command == "worker":
        from live_lab.worker import run
        run(args.once)
    elif args.command == "push":
        run_id = uuid.uuid4().hex
        started = time.perf_counter()
        for i in range(args.count):
            event = {"source": "simulator", "event_key": f"{run_id}-{i}",
                     "entity_id": f"order-{run_id}-{i % 100}", "version": i + 1,
                     "occurred_at": datetime.now(timezone.utc).isoformat(),
                     "payload": {"schema_version": 1, "status": "updated", "value": i}}
            raw = json.dumps(event).encode()
            for _ in range(2 if i % args.duplicate_every == 0 else 1):
                request = urllib.request.Request(args.url, data=raw,
                    headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(request, timeout=10) as response:
                    response.read()
            time.sleep(1 / args.rate)
        print(json.dumps({"unique_events": args.count, "seconds": time.perf_counter() - started}))
    elif args.command == "generate":
        # Isolated storage lab: no API side effects, bounded COPY transactions.
        with connect() as conn:
            with conn.transaction():
                conn.execute("""CREATE TABLE IF NOT EXISTS course.measurements (
                    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                    entity_id integer NOT NULL, received_at timestamptz NOT NULL,
                    payload jsonb NOT NULL)""")
            start = time.perf_counter()
            for offset in range(0, args.rows, args.batch):
                with conn.transaction():
                    with conn.cursor().copy("""COPY course.measurements
                        (entity_id,received_at,payload) FROM STDIN""") as copy:
                        for i in range(offset, min(offset + args.batch, args.rows)):
                            copy.write_row((i % 1000, datetime.now(timezone.utc),
                                            json.dumps({"value": i, "padding": "x" * 100})))
            print(json.dumps({"rows": args.rows, "seconds": time.perf_counter() - start}))
    else:
        path = Path("sql/001_schema.sql") if args.command == "init" else args.file
        # One query message per file. Use psql for VACUUM/mixed transaction scripts.
        with connect() as conn:
            conn.autocommit = True
            with conn.cursor() as cursor:
                cursor.execute(path.read_text(encoding="utf-8"))
                while True:
                    if cursor.description:
                        for row in cursor:
                            print(row)
                    if not cursor.nextset():
                        break


if __name__ == "__main__":
    main()
