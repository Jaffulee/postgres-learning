import json
import time
import socket
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import psycopg
from psycopg.types.json import Jsonb

from live_lab.db import connect
from live_lab.events import ingest, validate_json


def serve(mode, port, fault="none"):
    class Handler(BaseHTTPRequestHandler):
        def setup(self):
            super().setup()
            self.connection.settimeout(10)

        def log_message(self, *args):
            pass  # Avoid logging potentially sensitive request paths.

        def reply(self, status, body):
            raw = json.dumps(body).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            try:
                self.wfile.write(raw)
            except (BrokenPipeError, ConnectionResetError):
                pass

        def do_POST(self):
            if self.path != ("/events" if mode == "ingest" else "/receive"):
                return self.reply(404, {"error": "unknown endpoint"})
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 65536:
                    return self.reply(413, {"error": "body must be 1..65536 bytes"})
                raw = self.rfile.read(size)
                if len(raw) != size:
                    raise ValueError("incomplete request body")
                body = json.loads(raw)
                validate_json(body)
                if mode == "receiver" and fault == "500":
                    return self.reply(500, {"error": "injected failure"})
                if mode == "receiver" and fault == "timeout":
                    time.sleep(6)
                with connect() as conn:
                    if mode == "ingest":
                        event_id, created = ingest(conn, body)
                        result = {"event_id": event_id, "created": created}
                    else:
                        key = self.headers.get("Idempotency-Key", "")
                        if not key or len(key) > 200:
                            raise ValueError("missing or invalid Idempotency-Key")
                        row = conn.execute("""INSERT INTO course.receipts (delivery_key,payload)
                            VALUES (%s,%s) ON CONFLICT DO NOTHING RETURNING delivery_key""",
                            (key, Jsonb(body))).fetchone()
                        identical = conn.execute("SELECT payload=%s FROM course.receipts WHERE delivery_key=%s", (Jsonb(body), key)).fetchone()[0]
                        if not identical:
                            raise ValueError("delivery key reused with different content")
                        result = {"created": row is not None}
                return self.reply(200, result)
            except socket.timeout:
                return self.reply(408, {"error": "request body timed out"})
            except (UnicodeError, RecursionError):
                return self.reply(400, {"error": "expected representable UTF-8 JSON"})
            except (ValueError, TypeError) as exc:
                return self.reply(400, {"error": str(exc)})
            except psycopg.Error as exc:
                return self.reply(503, {"error": "database failure", "sqlstate": exc.sqlstate})

    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.timeout = 1
    print(f"{mode} listening on http://127.0.0.1:{port}; fault={fault}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
