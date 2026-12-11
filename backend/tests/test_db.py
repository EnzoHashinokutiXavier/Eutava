from app.db import get_connection, init_db
from app.models import get_user
from conftest import TEST_EMAIL, TEST_NAME, TEST_HASH

# the user_id fixture (and the database cleanup) is in conftest.py

# AI usage: helped plan the tests and suggested using information_schema.tables to check whether the tables were created correctly
# get_connection has no test of its own because all the tests that use the database already depend on it

# tables that schema.sql must create
TEST_TABLES = ["users", "courses", "schedule", "attendance", "holidays"]


# after init_db all the tables from schema.sql must exist
def test_init_db_creates_tables():
    init_db()
    with get_connection() as conn:
        with conn.cursor() as cur:
            # information_schema.tables (internal PostgreSQL table) lists all the tables in the database
            cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'")
            tables = [row[0] for row in cur.fetchall()] # each row is a tuple (table_name,)
    for table in TEST_TABLES:
        assert table in tables

# init_db must not delete the data that is already in the database
def test_init_db_keeps_data(user_id):
    init_db()
    assert get_user(TEST_EMAIL) == (user_id, TEST_NAME, TEST_HASH)
