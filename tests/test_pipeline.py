from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import os
from pathlib import Path
import uuid
import json
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request

from dotenv import load_dotenv
from psycopg.conninfo import conninfo_to_dict
import pytest

from live_lab.db import connect
from live_lab.events import ingest
from live_lab.worker import claim, finish, deliver_once

load_dotenv()
pytestmark = pytest.mark.integration


@pytest.fixture
def database():
    url = os.environ.get("TEST_DATABASE_URL")
    if not url:
        pytest.skip("TEST_DATABASE_URL not set; use a dedicated *_test database")
    dbname = conninfo_to_dict(url).get("dbname", "")
    if not dbname.endswith("_test"):
        pytest.fail("Refusing destructive fixture: database name must end _test")
    main = os.environ.get("DATABASE_URL")
    if main and dbname == conninfo_to_dict(main).get("dbname"):
        pytest.fail("Refusing to use the main database for tests")
    with connect(url) as conn:
        conn.execute(Path("sql/001_schema.sql").read_text(encoding="utf-8"))
        conn.execute("TRUNCATE course.receipts,course.outbox,course.current_state,course.events RESTART IDENTITY")
    return url


def event(version=1, key=None):
    return {"source": "tests", "event_key": key or uuid.uuid4().hex,
            "entity_id": "order-1", "version": version,
            "occurred_at": datetime.now(timezone.utc).isoformat(), "payload": {"value": version}}


def test_duplicate_and_conflicting_replay(database):
    value = event()
    with connect(database) as conn:
        first = ingest(conn, value)
        assert first[1] is True
        assert ingest(conn, value) == (first[0], False)
        with pytest.raises(ValueError):
            ingest(conn, {**value, "payload": {"value": 999}})
        with pytest.raises(ValueError):
            ingest(conn, {**value, "payload": {"value": True}})
        assert conn.execute("SELECT count(*) FROM course.outbox").fetchone()[0] == 1


def test_rollback_and_late_event(database):
    with connect(database) as conn:
        ingest(conn, event(2))
        ingest(conn, event(1))
        with pytest.raises(RuntimeError):
            with conn.transaction():
                ingest(conn, event(3))
                raise RuntimeError("injected")
        assert conn.execute("SELECT version FROM course.current_state").fetchone()[0] == 2
        assert conn.execute("SELECT count(*) FROM course.events").fetchone()[0] == 2
        assert conn.execute("SELECT count(*) FROM course.outbox").fetchone()[0] == 2


def test_concurrent_duplicate(database):
    value = event()
    def insert(_):
        with connect(database) as conn:
            return ingest(conn, value)
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(insert, range(8)))
    assert sum(created for _, created in results) == 1
    assert len({identity for identity, _ in results}) == 1


def test_claims_and_stale_token(database):
    with connect(database) as conn:
        ingest(conn, event(1))
        ingest(conn, event(2))
        first = claim(conn)
        second = claim(conn)
        assert first[0] != second[0]
        assert claim(conn) is None
        with conn.transaction():
            conn.execute("UPDATE course.outbox SET lease_until=clock_timestamp()-interval '1 second' WHERE id=%s", (first[0],))
        new = claim(conn)
        assert new[0] == first[0] and new[3] != first[3]
        assert finish(conn, first) is False
        assert finish(conn, new) is True


def test_backoff_and_exhaustion(database):
    with connect(database) as conn:
        ingest(conn, event())
        for attempt in range(1, 6):
            job = claim(conn)
            assert job[2] == attempt
            assert finish(conn, job, "HTTP 500")
            with conn.transaction():
                conn.execute("UPDATE course.outbox SET available_at=clock_timestamp()-interval '1 second'")
        with conn.transaction():
            assert conn.execute("SELECT status,attempts FROM course.outbox").fetchone() == ("dead", 5)
        assert claim(conn) is None


@pytest.mark.parametrize("fault", ["500", "timeout"])
def test_http_failure_and_ambiguous_receipt(database, monkeypatch, fault):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    process = subprocess.Popen([sys.executable, "-m", "live_lab.cli", "serve",
        "receiver", "--port", str(port), "--fault", fault],
        env={**os.environ, "DATABASE_URL": database},
        stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    try:
        for _ in range(100):
            if process.poll() is not None:
                pytest.fail(process.stderr.read().decode())
            try:
                with socket.create_connection(("127.0.0.1", port), timeout=0.1):
                    break
            except OSError:
                time.sleep(0.05)
        else:
            pytest.fail("HTTP server did not start")
        monkeypatch.setenv("DELIVERY_URL", f"http://127.0.0.1:{port}/receive")
        with connect(database) as conn:
            ingest(conn, event())
            assert deliver_once(conn)
            with conn.transaction():
                status, attempts, error = conn.execute(
                    "SELECT status,attempts,last_error FROM course.outbox").fetchone()
                assert (status, attempts) == ("pending", 1)
                assert error == ("HTTP 500" if fault == "500" else "TimeoutError")
            if fault == "timeout":
                # The receiver commits AFTER the worker times out: transport failure
                # does not establish that the remote side effect failed.
                for _ in range(100):
                    with conn.transaction():
                        count = conn.execute("SELECT count(*) FROM course.receipts").fetchone()[0]
                    if count:
                        break
                    time.sleep(0.05)
                assert count == 1
            else:
                with conn.transaction():
                    assert conn.execute("SELECT count(*) FROM course.receipts").fetchone()[0] == 0
    finally:
        process.terminate()
        process.communicate(timeout=10)


def test_http_push_and_idempotent_receiver(database, monkeypatch):
    # Real HTTP processes, synthetic events, random local ports, guaranteed cleanup.
    ports = []
    for _ in range(2):
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            ports.append(sock.getsockname()[1])
    env = {**os.environ, "DATABASE_URL": database}
    processes = []
    try:
        for mode, port in zip(("ingest", "receiver"), ports):
            process = subprocess.Popen([sys.executable, "-m", "live_lab.cli", "serve", mode,
                "--port", str(port)], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
            processes.append(process)
            for _ in range(100):
                if process.poll() is not None:
                    pytest.fail(process.stderr.read().decode())
                try:
                    with socket.create_connection(("127.0.0.1", port), timeout=0.1):
                        break
                except OSError:
                    time.sleep(0.05)
            else:
                pytest.fail("HTTP server did not start")
        value = event()
        def post(port, path, body, headers=None):
            request = urllib.request.Request(f"http://127.0.0.1:{port}/{path}",
                data=json.dumps(body).encode(), headers={"Content-Type": "application/json", **(headers or {})})
            with urllib.request.urlopen(request, timeout=10) as response:
                return json.load(response)
        assert post(ports[0], "events", value)["created"] is True
        assert post(ports[0], "events", value)["created"] is False
        for invalid in ({**value, "payload": {"value": float("nan")}},
                        {**value, "source": "bad\x00source"},
                        {**value, "payload": {"value": "\ud800"}}):
            with pytest.raises(urllib.error.HTTPError) as invalid_response:
                post(ports[0], "events", invalid)
            assert invalid_response.value.code == 400
            invalid_response.value.close()
        # Invalid encodings and nesting fail at the HTTP boundary, before SQL.
        for raw in (b'\xff', b'[' * 2000 + b'0' + b']' * 2000):
            request = urllib.request.Request(f"http://127.0.0.1:{ports[0]}/events", data=raw)
            with pytest.raises(urllib.error.HTTPError) as malformed:
                urllib.request.urlopen(request, timeout=10)
            assert malformed.value.code == 400
            malformed.value.close()
        with socket.create_connection(("127.0.0.1", ports[0]), timeout=15) as partial:
            partial.sendall(b"POST /events HTTP/1.0\r\nContent-Length: 10\r\n\r\n{")
            assert b"408" in partial.recv(4096).split(b"\r\n", 1)[0]
        with pytest.raises(urllib.error.HTTPError) as failure:
            post(ports[0], "events", {**value, "payload": {"changed": True}})
        assert failure.value.code == 400
        failure.value.close()
        monkeypatch.setenv("DELIVERY_URL", f"http://127.0.0.1:{ports[1]}/receive")
        with connect(database) as conn:
            assert deliver_once(conn)
            with conn.transaction():
                row = conn.execute("SELECT event_id,status FROM course.outbox").fetchone()
                assert row[1] == "delivered"
                envelope = conn.execute("SELECT payload FROM course.receipts").fetchone()[0]
                assert envelope["entity_id"] == value["entity_id"]
                assert envelope["version"] == 1
            assert post(ports[1], "receive", envelope, {"Idempotency-Key": f"event-{row[0]}"})["created"] is False
            with pytest.raises(urllib.error.HTTPError) as conflict:
                post(ports[1], "receive", {**envelope, "version": True},
                     {"Idempotency-Key": f"event-{row[0]}"})
            assert conflict.value.code == 400
            conflict.value.close()
            with conn.transaction():
                assert conn.execute("SELECT count(*) FROM course.receipts").fetchone()[0] == 1
    finally:
        for process in processes:
            process.terminate()
            process.communicate(timeout=10)
