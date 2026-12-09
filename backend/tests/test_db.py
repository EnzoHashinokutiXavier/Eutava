from app.db import get_connection, init_db
from app.models import get_user
from conftest import TEST_EMAIL, TEST_NAME, TEST_HASH

# a fixture user_id (e a limpeza do banco) fica no conftest.py

# uso de ia : ajudou a planejar os testes e deu sugestão de usar information_schema.tables para verificar se as tabelas foram criadas corretamente
# get_connection nao tem teste proprio porque todos os testes que usam o banco ja dependem dele

# tabelas que o schema.sql deve criar
TEST_TABLES = ["users", "courses", "schedule", "attendance", "holidays"]


# depois do init_db todas as tabelas do schema.sql devem existir
def test_init_db_creates_tables():
    init_db()
    with get_connection() as conn:
        with conn.cursor() as cur:
            # information_schema.tables (tabela interna do PostgreSQL) lista todas as tabelas do banco
            cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'")
            tables = [row[0] for row in cur.fetchall()] # cada row é uma tupla (table_name,)
    for table in TEST_TABLES:
        assert table in tables

# init_db não deve apagar os dados que já estão no banco
def test_init_db_keeps_data(user_id):
    init_db()
    assert get_user(TEST_EMAIL) == (user_id, TEST_NAME, TEST_HASH)
