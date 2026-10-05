import pytest
from concurrent.futures import ThreadPoolExecutor
import uuid

from examples.transaction_retry import demonstrate, retry_transaction
from examples.receiver_projection import demonstrate as receiver_demo, receive, setup
from live_lab.db import connect

# Reuse the safety-checked dedicated database fixture, not the main lab.
from test_pipeline import database  # noqa: F401


@pytest.mark.integration
def test_serialization_retries_preserve_competing_write(database):
    assert demonstrate(database) == 2


@pytest.mark.integration
def test_receiver_audit_and_late_event(database):
    assert receiver_demo(database) == (2, 2)


@pytest.mark.integration
def test_equal_versions_retain_first_projection(database):
    from test_pipeline import event
    first = {**event(2), "entity_id": uuid.uuid4().hex, "payload": {"status": "first"}}
    second = {**first, "event_key": uuid.uuid4().hex, "payload": {"status": "second"}}
    with connect(database) as conn:
        setup(conn)
        assert receive(conn, first) == (True, True)
        assert receive(conn, second) == (True, False)
        assert conn.execute("SELECT payload FROM course.receiver_state WHERE source=%s AND entity_id=%s",
                            (first['source'], first['entity_id'])).fetchone()[0] == first['payload']
        assert conn.execute("SELECT count(*) FROM course.receiver_audit WHERE source=%s AND event_key IN (%s,%s)",
                            (first['source'], first['event_key'], second['event_key'])).fetchone()[0] == 2


@pytest.mark.integration
def test_receiver_projection_failure_rolls_back_receipt(database):
    import psycopg
    from test_pipeline import event
    value = event()
    with connect(database) as conn:
        conn.autocommit = True
        setup(conn)
        # Simulate a receiver-side business rule rejecting the side effect.
        # A scratch-table trigger injects failure after the audit insertion.
        # Drop it before committing; pg_temp function disappears on connection close.
        with conn.transaction():
            conn.execute("""CREATE FUNCTION pg_temp.reject_projection() RETURNS trigger
                LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'injected'; END $$""")
            conn.execute("""CREATE TRIGGER reject_example BEFORE INSERT ON course.receiver_state
                FOR EACH ROW EXECUTE FUNCTION pg_temp.reject_projection()""")
            with pytest.raises(psycopg.Error):
                receive(conn, value)
            assert conn.execute("SELECT count(*) FROM course.receiver_audit WHERE source=%s AND event_key=%s",
                                (value['source'], value['event_key'])).fetchone()[0] == 0
            conn.execute("DROP TRIGGER reject_example ON course.receiver_state")


@pytest.mark.integration
def test_concurrent_receiver_versions(database):
    from test_pipeline import event
    identity = uuid.uuid4().hex
    values = [{**event(version), "entity_id": identity} for version in (4, 1, 3, 2)]
    with connect(database) as conn:
        setup(conn)
    def deliver(value):
        with connect(database) as conn:
            return receive(conn, value)
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(deliver, values))
    assert all(created for created, _ in results)
    with connect(database) as conn:
        assert conn.execute("SELECT version FROM course.receiver_state WHERE source=%s AND entity_id=%s",
                            (values[0]['source'], identity)).fetchone()[0] == 4
        assert conn.execute("SELECT count(*) FROM course.receiver_audit WHERE envelope->>'entity_id'=%s",
                            (identity,)).fetchone()[0] == 4


@pytest.mark.integration
@pytest.mark.parametrize("sqlstate,expected_attempts", [("40001", 3), ("40P01", 3), ("23514", 1)])
def test_retry_exhaustion_rolls_back(database, sqlstate, expected_attempts):
    import psycopg
    attempts = []
    with connect(database) as conn:
        conn.autocommit = True
        conn.execute("CREATE TEMP TABLE retry_evidence (attempt integer)")
        def fail(session, attempt):
            attempts.append(attempt)
            session.execute("INSERT INTO retry_evidence VALUES (%s)", (attempt,))
            # The SQLSTATE comes from this fixed parametrization, not user input.
            session.execute(f"DO $$ BEGIN RAISE EXCEPTION 'injected' USING ERRCODE='{sqlstate}'; END $$")
        with pytest.raises(psycopg.Error) as failure:
            retry_transaction(conn, fail)
        assert failure.value.sqlstate == sqlstate
        assert len(attempts) == expected_attempts
        assert conn.execute("SELECT count(*) FROM retry_evidence").fetchone()[0] == 0
