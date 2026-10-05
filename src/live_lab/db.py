import os

import psycopg
from dotenv import load_dotenv


def connect(url=None):
    load_dotenv()
    return psycopg.connect(url or os.environ["DATABASE_URL"],
                           application_name="postgres-live-course",
                           connect_timeout=5,
                           options="-c statement_timeout=10000 -c lock_timeout=3000")
