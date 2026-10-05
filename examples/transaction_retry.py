"""Module 04: force a serialization conflict, then retry a complete transaction."""
import random
import time
import uuid

import psycopg
from psycopg.pq import TransactionStatus

from live_lab.db import connect


def retry_transaction(conn, operation, max_attempts=3):
    """The callback may run again; keep HTTP and other external effects outside it."""
    if max_attempts < 1:
        raise ValueError("max_attempts must be positive")
    if not conn.autocommit or conn.info.transaction_status != TransactionStatus.IDLE:
        raise ValueError("retry requires an idle autocommit connection")
    for attempt in range(1, max_attempts + 1):
        try:
            with conn.transaction():
                conn.execute("SET TRANSACTION ISOLATION LEVEL SERIALIZABLE")
                result = operation(conn, attempt)
            return result
        except psycopg.Error as exc:
            # Exiting transaction() has rolled back BEFORE the next attempt.
            if exc.sqlstate not in {"40001", "40P01"} or attempt == max_attempts:
                raise
            print(f"attempt {attempt}: rolled back {exc.sqlstate}; retrying")
            time.sleep(random.uniform(0, min(0.5, 0.05 * 2**attempt)))


def demonstrate(url=None):
    key = uuid.uuid4().hex
    with connect(url) as conn, connect(url) as competitor:
        conn.autocommit = True
        competitor.autocommit = True
        conn.execute("""CREATE TABLE IF NOT EXISTS course.retry_accounts (
            id text PRIMARY KEY, balance integer NOT NULL)""")
        conn.execute("INSERT INTO course.retry_accounts VALUES (%s,0)", (key,))

        def increment(session, attempt):
            observed = session.execute("SELECT balance FROM course.retry_accounts WHERE id=%s",
                                       (key,)).fetchone()[0]
            if attempt == 1:
                # Another session commits AFTER our serializable snapshot was read.
                competitor.execute("UPDATE course.retry_accounts SET balance=balance+1 WHERE id=%s",
                                   (key,))
            session.execute("UPDATE course.retry_accounts SET balance=%s WHERE id=%s",
                            (observed + 1, key))
            return observed + 1

        balance = retry_transaction(conn, increment)
        assert balance == 2
        print(f"final balance: {balance}; competing increment preserved")
        return balance


if __name__ == "__main__":
    demonstrate()
