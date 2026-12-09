import pytest
from datetime import date
from app.models import create_user, get_user, delete_user, create_course, add_holiday
from app.main import app as flask_app  # "as flask_app" para não confundir com a pasta "app"

# uso de ia : programa não estava rodando pelo conflito do import de app. a ia mostrou como mudar o nome de um import para evitar conflito com o nome da pasta "app".

#  os três arquivos de rota vão precisar das mesmas fixtures que reuni aqui 

# client usando o app real de main.py, com WTF_CSRF_ENABLED False porque POST falha pelo CSRFProtect.
# user_id e course_id foram movidos de test_models.py para cá.
# um helper login(client, user_id) parecido com o de test_decorators.py.

# uso de ia : a criação este arquivo foi recomendada para centralizar fixtures e helpers que são usados em vários arquivos de teste. Isso evita duplicação de código e facilita a manutenção dos testes.

# o pytest verifica este arquivo antes de rodar os testes 
# as fixtures neste arquivo podem ser usadas em qualquer teste sem precisar impotar

# uso de ia : em uma revisão a IA identificou constantes repetidas em test_models.py, test_routes.py e test_holidays.py que sobraram da criação deste arquivo e as movemos para cá, para os testes e a limpeza do banco usarem sempre os mesmos valores


# usuário para teste
TEST_NAME = "test_user"
TEST_EMAIL = "test_email"
TEST_HASH = "test_hash"

# segundo usuario, usado para testar regras entre usuarios diferentes
TEST_OTHER_NAME = "test_other_user"

# emails que outros testes também criam
# remover todos na limpeza do banco
TEST_OTHER_EMAIL = "test_other_email"
TEST_NEW_EMAIL = "test_new_email"
# email em formato valido, usado no register e no change_email
TEST_VALID_EMAIL = "test_valid@example.com"
TEST_EMAILS = [TEST_EMAIL, TEST_OTHER_EMAIL, TEST_NEW_EMAIL, TEST_VALID_EMAIL]

# matéria para teste
TEST_COURSE_NAME = "test_course"
TEST_ABSENCE_LIMIT = 10
TEST_DEFAULT_PRESENCE = True
TEST_START_DATE = date(2026, 2, 1)
TEST_END_DATE = date(2026, 6, 30)
TEST_SCHEDULE = {0: 2, 2: 1, 4: 3}  # segunda: 2 aulas, quarta: 1, sexta: 3

# feriado para teste
TEST_HOLIDAY_START = date(2026, 4, 20)
TEST_HOLIDAY_END = date(2026, 4, 22)
TEST_HOLIDAY_DESC = "test_holiday"



# limpa residuos de usuários de teste no banco
def cleanup():
    # para cada email de teste
    for email in TEST_EMAILS:
        user = get_user(email)
        # se encontrar usuário com o email, remove ele do banco
        if user is not None:
            delete_user(user[0])  # user[0] é o id do usuário



# cria o usuário de teste antes de cada teste e remove depois, para os testes não dependerem da ordem
@pytest.fixture
def user_id():
    cleanup()  # limpa antes de criar o usuário de teste
    userid = create_user(TEST_NAME, TEST_EMAIL, TEST_HASH) 
    yield userid  # entrega o id para o teste 
    cleanup()  # depois que o teste termina, limpa de novo

# O teste não precisa se preocupar com a criação e remoção do usuário, ele só recebe o id pelo yield. 

# cria uma matéria para o usuário de teste
# removida junto com o usuário ON DELETE CASCADE
@pytest.fixture
def course_id(user_id):
    return create_course(user_id, TEST_COURSE_NAME, TEST_ABSENCE_LIMIT, TEST_DEFAULT_PRESENCE, TEST_START_DATE, TEST_END_DATE, TEST_SCHEDULE)

# cria um feriado para o usuário de teste
# removido junto com o usuário ON DELETE CASCADE
@pytest.fixture
def holiday_id(user_id):
    return add_holiday(TEST_HOLIDAY_START, TEST_HOLIDAY_END, TEST_HOLIDAY_DESC, user_id)



# client simula um navegador fazendo requisições para o app real de main.py
@pytest.fixture
def client():
    flask_app.config["TESTING"] = True  # mostra os erros
    flask_app.config["WTF_CSRF_ENABLED"] = False  # desliga o CSRF para os testes não falharem

    yield flask_app.test_client()  # entrega o client para o teste

    # volta a configuração padrão 
    flask_app.config["TESTING"] = False
    flask_app.config["WTF_CSRF_ENABLED"] = True



# simula um usuário logado colocando os dados direto na sessão do client
def login(client, user_id, name=TEST_NAME):
    with client.session_transaction() as sessao:
        sessao["user_id"] = user_id  # usado pelo login_required e pelas rotas
        sessao["user"] = name  # usado pela home e pela sidebar 
