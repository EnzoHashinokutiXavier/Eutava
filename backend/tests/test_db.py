from app.db import get_connection, init_db, SCHEMA_PATH
from app.models import get_user
from conftest import TEST_EMAIL, TEST_NAME, TEST_HASH

# a fixture user_id (e a limpeza do banco) fica no conftest.py

# uso de ia : ajudou a descobrir quais casos testar

# tabelas que o schema.sql deve criar
TEST_TABLES = ["users", "courses", "schedule", "attendance", "holidays"]


# o arquivo schema.sql deve existir no caminho que o db.py monta
def test_schema_path_exists():
    assert SCHEMA_PATH.exists()
    assert SCHEMA_PATH.name == "schema.sql"

# get_connection deve abrir uma conexão que rode SQL
def test_get_connection():
    with get_connection() as conn:
        assert conn.closed == False # conexão aberta
        with conn.cursor() as cur:
            cur.execute("SELECT 1") # ver se o banco responde
            assert cur.fetchone() == (1,) # fetchone() devolve a linha como tupla

# a conexão deve fechar sozinha quando sai do bloco with
def test_get_connection_closes():
    with get_connection() as conn:
        pass
    assert conn.closed == True

# cada chamada de get_connection deve abrir uma conexão nova
def test_get_connection_new_each_time():
    with get_connection() as conn1, get_connection() as conn2:
        assert conn1 is not conn2

# IA : a ia recomendou fazer um teste que inicializa o banco duas vezes por causa do create table if not exists mas como não pretendemos criar novas tabelas, não faz sentido testar isso.

# depois do init_db todas as tabelas do schema.sql devem existir
def test_init_db_creates_tables():
    init_db()
    with get_connection() as conn:
        with conn.cursor() as cur:
            # information_schema.tables lista todas as tabelas do banco
            cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'")
            tables = [row[0] for row in cur.fetchall()] # cada row é uma tupla (table_name,)
    for table in TEST_TABLES:
        assert table in tables

# init_db não deve apagar os dados que já estão no banco
def test_init_db_keeps_data(user_id):
    init_db()
    assert get_user(TEST_EMAIL) == (user_id, TEST_NAME, TEST_HASH)
