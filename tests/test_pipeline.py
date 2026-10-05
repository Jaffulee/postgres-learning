from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import os
from pathlib import Path
import uuid

from dotenv import load_dotenv
from psycopg.conninfo import conninfo_to_dict
import pytest

from live_lab.db import connect
from live_lab.events import ingest
from live_lab.worker import claim, finish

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
