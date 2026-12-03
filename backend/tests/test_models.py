import pytest
from datetime import date
from app.attendance import Course
    
from app.models import user_exists, email_exists, create_user, get_user, get_user_hash, update_user_hash, delete_user, create_course, get_course, get_courses, get_schedule, get_user_info, update_user_name, update_user_email, update_course, delete_course, update_schedule, set_attendance, get_attendances, delete_attendance, add_holiday, get_holidays, delete_holiday, holiday_overlaps, build_course

# usuário para teste
TEST_NAME = "test_user"
TEST_EMAIL = "test_email"
TEST_HASH = "test_hash"

# segundo usuario, usado para testar regras entre usuarios diferentes
TEST_OTHER_NAME = "test_other_user"
TEST_OTHER_EMAIL = "test_other_email"

# email usado no teste de troca de email
TEST_NEW_EMAIL = "test_new_email"

# todos os emails criados pelos testes, para a limpeza remover todos
TEST_EMAILS = [TEST_EMAIL, TEST_OTHER_EMAIL, TEST_NEW_EMAIL]

# materia para teste
TEST_COURSE_NAME = "test_course"
TEST_ABSENCE_LIMIT = 10
TEST_DEFAULT_PRESENCE = True
TEST_START_DATE = date(2026, 2, 1)
TEST_END_DATE = date(2026, 6, 30)
TEST_SCHEDULE = {0: 2, 2: 1, 4: 3} # segunda: 2 aulas, quarta: 1 aula, sexta: 3 aulas

# dia de aula usado nos testes de presenca (segunda-feira dentro do periodo da materia)
TEST_DAY = date(2026, 3, 2)

TEST_HOLIDAY_START = date(2026, 4, 20)
TEST_HOLIDAY_END = date(2026, 4, 22)
TEST_HOLIDAY_DESC = "test_holiday"

# uso de ia : aprender a implementar corretamente os testes unitários para as funções do módulo models, garantindo que todas as funcionalidades sejam testadas corretamente e que os resultados esperados sejam validados. dicas para melhorar a organização dos testes. 
# uso de ia : em uma busca de origem de falha em teste foi recomendado deixar as informações das variáveis no início do código para serem acessadas por todos os testes e podendo alterar facilmente os valores e não interligando os testes.

# remove os usuarios de teste caso tenham sobrado de uma execucao anterior
def cleanup():
    # percorre cada email usado nos testes
    for email in TEST_EMAILS:
        user = get_user(email)
        # se existir um usuario com esse email, remove ele do banco
        if user is not None:
            delete_user(user[0])

# cria o usuario de teste antes de cada teste e remove depois, para os testes nao dependerem da ordem
@pytest.fixture  # fixture fornece um valor para os testes que precisam de um usuario criado
def user_id(): # passa id para os testes que precisam de um usuario criado
    cleanup() #limpa antes de criar o usuario de teste
    uid = create_user(TEST_NAME, TEST_EMAIL, TEST_HASH) # uid armazena o id do usuario criado
    yield uid # passa o id do usuario criado para os testes
    cleanup() # limpa depois de cada teste

# cria uma materia para o usuario de teste, removida junto com o usuario ON DELETE CASCADE
@pytest.fixture
def course_id(user_id):
    return create_course(user_id, TEST_COURSE_NAME, TEST_ABSENCE_LIMIT, TEST_DEFAULT_PRESENCE, TEST_START_DATE, TEST_END_DATE, TEST_SCHEDULE)

# cria um segundo usuario, depende de user_id para usar a mesma limpeza
@pytest.fixture
def other_user_id(user_id):
    return create_user(TEST_OTHER_NAME, TEST_OTHER_EMAIL, TEST_HASH)

# cria um feriado para o usuario de teste, removido junto com o usuario ON DELETE CASCADE
@pytest.fixture
def holiday_id(user_id):
    return add_holiday(TEST_HOLIDAY_START, TEST_HOLIDAY_END, TEST_HOLIDAY_DESC, user_id)

# para usuario que nao existe user_exists deve retornar False
def test_user_exists():
    assert user_exists("nonexistent_user") == False

# para email que nao existe email_exists deve retornar False
def test_email_exists():
    assert email_exists("nonexistent_email") == False

# create_user deve retornar o id e depois user_exists e email_exists devem retornar True
def test_create_user(user_id):
    assert isinstance(user_id, int)
    assert user_exists(TEST_NAME) == True
    assert email_exists(TEST_EMAIL) == True

# create_user com email repetido deve retornar None
def test_create_user_duplicate_email(user_id):
    assert create_user("other_user", TEST_EMAIL, "other_hash") is None

# get_user deve retornar (id, nome, hash) buscando pelo email
def test_get_user(user_id):
    assert get_user(TEST_EMAIL) == (user_id, TEST_NAME, TEST_HASH)

# get_user para email que nao existe deve retornar None
def test_get_user_nonexistent():
    assert get_user("nonexistent_email") is None

# get_user_hash deve retornar o hash correto do usuario
def test_get_user_hash(user_id):
    assert get_user_hash(user_id) == TEST_HASH

# update_user_hash deve atualizar o hash do usuario e retornar True
def test_update_user_hash(user_id):
    assert update_user_hash(user_id, "new_hash") == True
    assert get_user_hash(user_id) == "new_hash"

# get_user_info deve retornar (nome, email) do usuario
def test_get_user_info(user_id):
    assert get_user_info(user_id) == (TEST_NAME, TEST_EMAIL)

# get_user_info para usuario que nao existe deve retornar None
def test_get_user_info_nonexistent():
    assert get_user_info(999999) is None

# update_user_name deve trocar o nome e manter o email
def test_update_user_name(user_id):
    assert update_user_name(user_id, "new_name") == True
    assert get_user_info(user_id) == ("new_name", TEST_EMAIL)

# update_user_name para usuario que nao existe deve retornar False
def test_update_user_name_nonexistent():
    assert update_user_name(999999, "new_name") == False

# update_user_email deve trocar o email e o email antigo deixa de existir
def test_update_user_email(user_id):
    assert update_user_email(user_id, TEST_NEW_EMAIL) == True
    assert get_user_info(user_id) == (TEST_NAME, TEST_NEW_EMAIL)
    assert email_exists(TEST_EMAIL) == False

# update_user_email com email de outra conta deve retornar None e nao mudar nada
def test_update_user_email_duplicate(user_id, other_user_id):
    assert update_user_email(other_user_id, TEST_EMAIL) is None
    assert get_user_info(other_user_id) == (TEST_OTHER_NAME, TEST_OTHER_EMAIL)

# update_user_email para usuario que nao existe deve retornar False
def test_update_user_email_nonexistent():
    assert update_user_email(999999, TEST_NEW_EMAIL) == False    

# delete_user para usuario que nao existe deve retornar False
def test_delete_user_nonexistent():
    assert delete_user(999999) == False

# delete_user deve remover o usuario e retornar True, depois user_exists e email_exists devem retornar False
def test_delete_user(user_id):
    assert delete_user(user_id) == True
    assert user_exists(TEST_NAME) == False
    assert email_exists(TEST_EMAIL) == False

# create_course deve retornar o id da materia criada
def test_create_course(course_id):
    assert isinstance(course_id, int)

# get_course deve retornar (id, nome, limite de faltas, presenca padrao, inicio, fim)
def test_get_course(user_id, course_id):
    assert get_course(course_id, user_id) == (course_id, TEST_COURSE_NAME, TEST_ABSENCE_LIMIT, TEST_DEFAULT_PRESENCE, TEST_START_DATE, TEST_END_DATE)

# get_course para materia que nao existe deve retornar None
def test_get_course_nonexistent(user_id):
    assert get_course(999999, user_id) is None

# get_course nao deve retornar materia de outro usuario
def test_get_course_other_user(user_id, course_id):
    assert get_course(course_id, 999999) is None

# get_courses deve retornar as materias do usuario ordenadas pelo nome
def test_get_courses(user_id, course_id):
    other_id = create_course(user_id, "a_course", 5, False, TEST_START_DATE, TEST_END_DATE, {1: 1})
    courses = get_courses(user_id)
    assert [c[0] for c in courses] == [other_id, course_id]
    assert courses[1] == (course_id, TEST_COURSE_NAME, TEST_ABSENCE_LIMIT, TEST_DEFAULT_PRESENCE, TEST_START_DATE, TEST_END_DATE)

# get_courses para usuario sem materias deve retornar lista vazia
def test_get_courses_empty(user_id):
    assert get_courses(user_id) == []

# get_schedule deve retornar o dict {dia da semana: quantidade de aulas} passado no create_course
def test_get_schedule(course_id):
    assert get_schedule(course_id) == TEST_SCHEDULE

# get_schedule para materia que nao existe deve retornar dict vazio
def test_get_schedule_nonexistent():
    assert get_schedule(999999) == {}


# update_course deve alterar os dados da materia e retornar True
def test_update_course(user_id, course_id):
    assert update_course(course_id, user_id, "new_course", 3, False, TEST_START_DATE, TEST_END_DATE) == True
    assert get_course(course_id, user_id) == (course_id, "new_course", 3, False, TEST_START_DATE, TEST_END_DATE)

# update_course com data final antes da inicial deve retornar None e nao alterar a materia
def test_update_course_invalid_dates(user_id, course_id):
    assert update_course(course_id, user_id, "new_course", 3, False, TEST_END_DATE, TEST_START_DATE) is None
    assert get_course(course_id, user_id) == (course_id, TEST_COURSE_NAME, TEST_ABSENCE_LIMIT, TEST_DEFAULT_PRESENCE, TEST_START_DATE, TEST_END_DATE)

# update_course com limite de faltas negativo deve retornar None
def test_update_course_negative_limit(user_id, course_id):
    assert update_course(course_id, user_id, "new_course", -1, False, TEST_START_DATE, TEST_END_DATE) is None

# update_course nao deve alterar materia de outro usuario
def test_update_course_other_user(user_id, course_id):
    assert update_course(course_id, 999999, "new_course", 3, False, TEST_START_DATE, TEST_END_DATE) == False
    assert get_course(course_id, user_id)[1] == TEST_COURSE_NAME

# delete_course deve remover a materia e os horarios dela (ON DELETE CASCADE)
def test_delete_course(user_id, course_id):
    assert delete_course(course_id, user_id) == True
    assert get_course(course_id, user_id) is None
    assert get_schedule(course_id) == {}

# delete_course nao deve remover materia de outro usuario
def test_delete_course_other_user(user_id, course_id):
    assert delete_course(course_id, 999999) == False
    assert get_course(course_id, user_id) is not None

# update_schedule deve trocar os horarios antigos pelos novos
def test_update_schedule(course_id):
    new_schedule = {1: 2, 3: 1} # terca: 2 aulas, quinta: 1 aula
    assert update_schedule(course_id, new_schedule) == True
    assert get_schedule(course_id) == new_schedule

# update_schedule com dia da semana invalido deve retornar False e manter os horarios antigos
def test_update_schedule_invalid_weekday(course_id):
    invalid_schedule = {7: 1} # dia 7 nao existe, os dias vao de 0 a 6
    assert update_schedule(course_id, invalid_schedule) == False
    assert get_schedule(course_id) == TEST_SCHEDULE

# delete_user deve remover tambem as materias do usuario (ON DELETE CASCADE)
def test_delete_user_removes_courses(user_id, course_id):
    delete_user(user_id)
    assert get_course(course_id, user_id) is None
    assert get_schedule(course_id) == {}


# set_attendance deve salvar a presenca do dia e retornar o id
def test_set_attendance(course_id):
    attendance_id = set_attendance(course_id, TEST_DAY, 2, 1)
    assert isinstance(attendance_id, int)
    assert get_attendances(course_id) == {TEST_DAY: (2, 1)}

# set_attendance no mesmo dia deve atualizar o registro existente em vez de criar outro
def test_set_attendance_update(course_id):
    first_id = set_attendance(course_id, TEST_DAY, 2, 1)
    second_id = set_attendance(course_id, TEST_DAY, 2, 0)
    assert first_id == second_id
    assert get_attendances(course_id) == {TEST_DAY: (2, 0)}

# set_attendance com mais faltas do que aulas deve retornar None e nao salvar nada
def test_set_attendance_invalid(course_id):
    assert set_attendance(course_id, TEST_DAY, 2, 3) is None
    assert get_attendances(course_id) == {}

# get_attendances para materia sem presencas deve retornar dict vazio
def test_get_attendances_empty(course_id):
    assert get_attendances(course_id) == {}

# delete_attendance deve remover a presenca do dia e retornar True
def test_delete_attendance(course_id):
    set_attendance(course_id, TEST_DAY, 2, 1)
    assert delete_attendance(course_id, TEST_DAY) == True
    assert get_attendances(course_id) == {}

# delete_attendance para dia sem presenca deve retornar False
def test_delete_attendance_nonexistent(course_id):
    assert delete_attendance(course_id, TEST_DAY) == False


# add_holiday deve retornar o id do feriado criado
def test_add_holiday(holiday_id):
    assert isinstance(holiday_id, int)

# add_holiday com data final antes da inicial deve retornar None
def test_add_holiday_invalid_dates(user_id):
    assert add_holiday(TEST_HOLIDAY_END, TEST_HOLIDAY_START, TEST_HOLIDAY_DESC, user_id) is None

# get_holidays deve retornar (id, inicio, fim, descricao) ordenados pela data de inicio
def test_get_holidays(user_id, holiday_id):
    # feriado que comeca antes do feriado da fixture, entao deve vir primeiro na lista
    first_day = date(2026, 3, 1)
    first_id = add_holiday(first_day, first_day, "a_holiday", user_id)
    holidays = get_holidays(user_id)
    assert holidays == [
        (first_id, first_day, first_day, "a_holiday"),
        (holiday_id, TEST_HOLIDAY_START, TEST_HOLIDAY_END, TEST_HOLIDAY_DESC),
    ]

# get_holidays para usuario sem feriados deve retornar lista vazia
def test_get_holidays_empty(user_id):
    assert get_holidays(user_id) == []

# delete_holiday deve remover o feriado e retornar True
def test_delete_holiday(user_id, holiday_id):
    assert delete_holiday(user_id, holiday_id) == True
    assert get_holidays(user_id) == []

# delete_holiday nao deve remover feriado de outro usuario
def test_delete_holiday_other_user(user_id, holiday_id):
    assert delete_holiday(999999, holiday_id) == False
    assert len(get_holidays(user_id)) == 1

# holiday_overlaps deve retornar True quando o intervalo fica dentro de um feriado
def test_holiday_overlaps(user_id, holiday_id):
    assert holiday_overlaps(user_id, date(2026, 4, 21), date(2026, 4, 21)) == True

# holiday_overlaps deve retornar True quando o intervalo encosta no ultimo dia do feriado
def test_holiday_overlaps_same_day(user_id, holiday_id):
    assert holiday_overlaps(user_id, TEST_HOLIDAY_END, date(2026, 4, 25)) == True

# holiday_overlaps deve retornar False quando o intervalo comeca depois do feriado
def test_holiday_overlaps_no_overlap(user_id, holiday_id):
    assert holiday_overlaps(user_id, date(2026, 4, 23), date(2026, 4, 30)) == False

# holiday_overlaps nao deve considerar feriados de outro usuario
def test_holiday_overlaps_other_user(other_user_id, holiday_id):
    assert holiday_overlaps(other_user_id, TEST_HOLIDAY_START, TEST_HOLIDAY_END) == False

# delete_user deve remover tambem os feriados do usuario (ON DELETE CASCADE)
def test_delete_user_removes_holidays(user_id, holiday_id):
    delete_user(user_id)
    assert get_holidays(user_id) == []


# build_course deve montar o objeto Course com os dados do banco
def test_build_course(user_id, course_id, holiday_id):
    set_attendance(course_id, TEST_DAY, 2, 1)

    # busca no banco os dados que o build_course recebe
    row = get_course(course_id, user_id)
    user_holidays = get_holidays(user_id)

    course = build_course(row, user_holidays)

    assert isinstance(course, Course)
    assert course.name == TEST_COURSE_NAME
    assert course.max_abs == TEST_ABSENCE_LIMIT
    assert course.default_present == TEST_DEFAULT_PRESENCE
    assert course.start_date == TEST_START_DATE
    assert course.end_date == TEST_END_DATE
    assert course.schedule == TEST_SCHEDULE
    assert course.attendances == {TEST_DAY: (2, 1)}
    # os feriados ficam sem o holiday_id: (inicio, fim, descricao)
    assert course.holidays == [(TEST_HOLIDAY_START, TEST_HOLIDAY_END, TEST_HOLIDAY_DESC)]