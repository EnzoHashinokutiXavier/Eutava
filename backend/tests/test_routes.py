import pytest
from datetime import date
from flask import get_flashed_messages
from app.models import create_user, get_user, create_course, get_courses, get_course, get_schedule, get_attendances, set_attendance
from conftest import login, TEST_HASH, TEST_OTHER_NAME, TEST_OTHER_EMAIL, TEST_COURSE_NAME, TEST_ABSENCE_LIMIT, TEST_DEFAULT_PRESENCE, TEST_START_DATE, TEST_END_DATE, TEST_SCHEDULE

# uso de ia : ajudou a escolher quais casos testar nas rotas (campos invalidos, mes do calendario, usuario errado) e entender como implementar corretamente os testes  


# materia do segundo usuario, usada para testar que um usuario nao mexe na materia de outro
TEST_OTHER_COURSE = "other_course"

# dia dentro do periodo da materia
TEST_DAY = date(2026, 2, 2)


# cria um segundo usuario com uma materia dele
# removido na limpeza do conftest
@pytest.fixture
def other_course_id(user_id):
    other_id = create_user(TEST_OTHER_NAME, TEST_OTHER_EMAIL, TEST_HASH)
    return create_course(other_id, TEST_OTHER_COURSE, TEST_ABSENCE_LIMIT, TEST_DEFAULT_PRESENCE, TEST_START_DATE, TEST_END_DATE, TEST_SCHEDULE)

# busca as materias do segundo usuario direto no banco
# usado para conferir que elas nao foram alteradas/apagadas por outro usuario
def get_courses_of_other():
    other_user = get_user(TEST_OTHER_EMAIL)  
    other_id = other_user[0]
    return get_courses(other_id)

# monta o formulario de materia, os testes so mudam o campo que interessa
def course_form(name=TEST_COURSE_NAME, absence_limit=str(TEST_ABSENCE_LIMIT), start=TEST_START_DATE.isoformat(), end=TEST_END_DATE.isoformat(), default_presence="on", classes=None):

    # classes é um dict igual aos campos 0 a 6 do formulario
    # os numeros vao como texto porque o formulario do navegador sempre manda texto
    if classes is None:
        classes = {0: "2", 2: "1", 4: "3"}

    # uso de ia : sugeriu passar None para classes no parametro e criar o dict dentro da funcao, para evitar que o dict seja compartilhado entre os testes e cause efeitos colaterais

    # campos que sempre vao no formulario
    form = {
        "name": name,
        "absence_limit": absence_limit,
        "start_date": start,
        "end_date": end,
    }

    # default_presence "on" é o que o checkbox manda quando esta marcado
    # checkbox desmarcado nao manda nada, por isso so adiciona quando tem valor
    if default_presence:
        form["default_presence"] = default_presence

    # cada dia com aula vira um campo: classes_0 = segunda, classes_1 = terca ...
    for day, qtd in classes.items():
        form[f"classes_{day}"] = qtd

    return form

# monta o formulario de presenca
# action é o botao clicado ("clear" ou "noclass") e m é o mes do calendario
# os dois ficam None por padrao porque nem todo formulario manda
def attendance_form(day=TEST_DAY.isoformat(), qtd_classes="2", absences="0", action=None, m=None):
    form = {
        "date": day,
        "qtd_classes": qtd_classes,
        "absences": absences,
    }
    if action:
        form["action"] = action
    if m:
        form["m"] = m  # so o calendario manda o mes
    return form



# com login a pagina deve abrir e mostrar o nome da materia do usuario
def test_list_courses(client, user_id, course_id):
    login(client, user_id)
    response = client.get("/courses/")
    assert response.status_code == 200  # 200 = pagina abriu normal
    assert TEST_COURSE_NAME.encode() in response.data
    # response.data é bytes, por isso o encode()

# a pagina nao deve mostrar materias de outro usuario
def test_list_courses_other_user(client, user_id, other_course_id):
    login(client, user_id)
    response = client.get("/courses/")
    assert TEST_OTHER_COURSE.encode() not in response.data



# GET deve abrir o formulario de nova materia
def test_new_course_form(client, user_id):
    login(client, user_id)
    response = client.get("/courses/new")
    assert response.status_code == 200

# com dados validos deve salvar no banco, avisar com "success" e voltar para a lista
def test_new_course(client, user_id):
    login(client, user_id)

    # "with client" deixa ler as mensagens flash logo depois da requisicao
    with client:
        response = client.post("/courses/new", data=course_form())
        assert response.status_code == 302  # 302 = redirecionou
        assert response.headers["Location"].endswith("/courses/")
        assert get_flashed_messages(with_categories=True) == [("success", "Course created")]

    # confere se a materia foi salva no banco
    courses = get_courses(user_id)
    assert len(courses) == 1  # so uma materia foi criada

    # separa cada coluna da tupla em uma variavel para conferir uma por uma
    new_course_id, name, absence_limit, default_presence, start_date, end_date = courses[0]
    assert name == TEST_COURSE_NAME
    assert absence_limit == TEST_ABSENCE_LIMIT
    assert default_presence is True  # o checkbox foi marcado
    assert start_date == TEST_START_DATE
    assert end_date == TEST_END_DATE

    # confere os dias da semana com aula
    assert get_schedule(new_course_id) == TEST_SCHEDULE

# limite de faltas que nao é numero deve dar erro 400 e nao salvar nada
def test_new_course_invalid_values(client, user_id):
    login(client, user_id)
    form = course_form(absence_limit="abc")

    with client:
        response = client.post("/courses/new", data=form)
        assert response.status_code == 400  # 400 = formulario com problema
        assert get_flashed_messages(with_categories=True) == [("error", "Please fill in all fields with valid values")]

    assert get_courses(user_id) == []  # nenhuma materia foi salva

# quantidade de aulas tem que ser numero positivo
def test_new_course_invalid_classes(client, user_id):
    login(client, user_id)
    form = course_form(classes={0: "0"})  # segunda-feira com 0 aulas

    with client:
        response = client.post("/courses/new", data=form)
        assert response.status_code == 400
        assert get_flashed_messages(with_categories=True) == [("error", "Number of classes must be a positive number")]

    assert get_courses(user_id) == []

# sem nome deve dar erro 400 e nao salvar nada
def test_new_course_empty_name(client, user_id):
    login(client, user_id)
    form = course_form(name="   ")  # so espacos conta como vazio

    with client:
        response = client.post("/courses/new", data=form)
        assert response.status_code == 400
        assert get_flashed_messages(with_categories=True) == [("error", "Please enter the course name")]

    assert get_courses(user_id) == []

# limite de faltas negativo deve dar erro 400 e nao salvar nada
def test_new_course_negative_absence_limit(client, user_id):
    login(client, user_id)
    form = course_form(absence_limit="-1")

    with client:
        response = client.post("/courses/new", data=form)
        assert response.status_code == 400
        assert get_flashed_messages(with_categories=True) == [("error", "Absence limit can't be negative")]

    assert get_courses(user_id) == []

# data final antes da inicial deve dar erro 400 e nao salvar nada
def test_new_course_end_before_start(client, user_id):
    login(client, user_id)

    # inverte as datas de proposito: comeca em junho e termina em fevereiro
    wrong_start = TEST_END_DATE.isoformat()
    wrong_end = TEST_START_DATE.isoformat()
    form = course_form(start=wrong_start, end=wrong_end)

    with client:
        response = client.post("/courses/new", data=form)
        assert response.status_code == 400
        assert get_flashed_messages(with_categories=True) == [("error", "End date must be after start date")]

    assert get_courses(user_id) == []

# sem nenhum dia com aula deve dar erro 400 e nao salvar nada
def test_new_course_no_schedule(client, user_id):
    login(client, user_id)
    form = course_form(classes={})  # nenhum dia marcado

    with client:
        response = client.post("/courses/new", data=form)
        assert response.status_code == 400
        assert get_flashed_messages(with_categories=True) == [("error", "Select at least one weekday with classes")]

    assert get_courses(user_id) == []



# com login a pagina da materia deve abrir e mostrar o nome dela
def test_course_detail(client, user_id, course_id):
    login(client, user_id)
    response = client.get(f"/courses/{course_id}")
    assert response.status_code == 200
    assert TEST_COURSE_NAME.encode() in response.data

# o ?m= da URL escolhe o mes do calendario
def test_course_detail_month(client, user_id, course_id):
    login(client, user_id)
    response = client.get(f"/courses/{course_id}?m=2026-03")
    assert b"March 2026" in response.data  # titulo do calendario

# um usuario nao pode ver a materia de outro, deve avisar com "error" e voltar para a lista
def test_course_detail_other_user(client, user_id, other_course_id):
    login(client, user_id)
    with client:
        response = client.get(f"/courses/{other_course_id}")
        assert response.status_code == 302
        assert response.headers["Location"].endswith("/courses/")
        assert get_flashed_messages(with_categories=True) == [("error", "Course not found")]



# GET deve abrir o formulario ja preenchido com o nome da materia
def test_edit_course_form(client, user_id, course_id):
    login(client, user_id)
    response = client.get(f"/courses/{course_id}/edit")
    assert response.status_code == 200

    # o campo do nome deve vir preenchido no html: <input ... value="test_course">
    expected = f'value="{TEST_COURSE_NAME}"'
    assert expected.encode() in response.data

# com dados validos deve atualizar no banco, avisar com "success" e ir para a pagina da materia
def test_edit_course(client, user_id, course_id):
    login(client, user_id)

    # novos dados: outro nome, limite 5, checkbox desmarcado, aulas so terca e quinta
    form = course_form(
        name="new_name",
        absence_limit="5",
        default_presence=None,
        classes={1: "2", 3: "2"},
    )

    with client:
        response = client.post(f"/courses/{course_id}/edit", data=form)
        assert response.status_code == 302
        assert response.headers["Location"].endswith(f"/courses/{course_id}")
        assert get_flashed_messages(with_categories=True) == [("success", "Course updated")]

    # confere se mudou no banco
    course = get_course(course_id, user_id)
    assert course[1] == "new_name"   # nome
    assert course[2] == 5            # limite de faltas
    assert course[3] is False        # presenca padrao

    # o schedule antigo (seg, qua, sex) foi trocado pelo novo, nao somado
    assert get_schedule(course_id) == {1: 2, 3: 2}

# valores invalidos devem dar erro 400 e nao mudar nada
def test_edit_course_invalid_values(client, user_id, course_id):
    login(client, user_id)
    form = course_form(name="new_name", absence_limit="abc")

    with client:
        response = client.post(f"/courses/{course_id}/edit", data=form)
        assert response.status_code == 400
        assert get_flashed_messages(with_categories=True) == [("error", "Please fill in all fields with valid values")]

    # o nome continua o antigo
    course = get_course(course_id, user_id)
    assert course[1] == TEST_COURSE_NAME

# sem nome deve voltar para o formulario de edicao com "error" e nao mudar nada
# diferente do new_course, aqui os erros de validacao redirecionam em vez de devolver 400
def test_edit_course_empty_name(client, user_id, course_id):
    login(client, user_id)
    form = course_form(name="")

    with client:
        response = client.post(f"/courses/{course_id}/edit", data=form)
        assert response.status_code == 302
        assert response.headers["Location"].endswith(f"/courses/{course_id}/edit")
        assert get_flashed_messages(with_categories=True) == [("error", "Please enter the course name")]

    course = get_course(course_id, user_id)
    assert course[1] == TEST_COURSE_NAME

# um usuario nao pode editar a materia de outro, deve responder como se nao existisse
def test_edit_course_other_user(client, user_id, other_course_id):
    login(client, user_id)
    form = course_form(name="hacked")  # tenta trocar o nome da materia do outro

    with client:
        client.post(f"/courses/{other_course_id}/edit", data=form)
        assert get_flashed_messages(with_categories=True) == [("error", "Course not found")]

    # confere que o nome da materia do outro usuario nao mudou
    other_course = get_courses_of_other()[0]
    assert other_course[1] == TEST_OTHER_COURSE



# deve apagar a materia, avisar com "success" e voltar para a lista
def test_remove_course(client, user_id, course_id):
    login(client, user_id)
    with client:
        response = client.post(f"/courses/{course_id}/delete")
        assert response.status_code == 302
        assert response.headers["Location"].endswith("/courses/")
        assert get_flashed_messages(with_categories=True) == [("success", "Course deleted")]

    assert get_course(course_id, user_id) is None  # nao existe mais

# um usuario nao pode apagar a materia de outro, deve responder como se nao existisse
def test_remove_course_other_user(client, user_id, other_course_id):
    login(client, user_id)
    with client:
        client.post(f"/courses/{other_course_id}/delete")
        assert get_flashed_messages(with_categories=True) == [("error", "Course not found")]

    # a materia do outro continua la
    other_courses = get_courses_of_other()
    assert len(other_courses) == 1



# get_attendances devolve um dict {dia: (aulas, faltas)}

# com dados validos deve salvar a presenca, avisar com "success" e voltar para a home
def test_mark_attendance(client, user_id, course_id):
    login(client, user_id)
    url = f"/courses/{course_id}/attendance"
    form = attendance_form(qtd_classes="2", absences="1")  # 2 aulas, 1 falta

    with client:
        response = client.post(url, data=form)
        assert response.status_code == 302
        assert response.headers["Location"] == "/"  # sem o campo "m" volta para a home
        assert get_flashed_messages(with_categories=True) == [("success", "Attendance saved")]

    assert get_attendances(course_id) == {TEST_DAY: (2, 1)}

# vindo do calendario (com o campo "m") deve voltar para a pagina da materia no mesmo mes
def test_mark_attendance_back_to_calendar(client, user_id, course_id):
    login(client, user_id)
    url = f"/courses/{course_id}/attendance"
    form = attendance_form(m="2026-02")

    response = client.post(url, data=form)
    assert response.headers["Location"].endswith(f"/courses/{course_id}?m=2026-02")

# botao "No class" deve salvar 0 aulas e 0 faltas, mesmo que o form mande outros numeros
def test_mark_attendance_no_class(client, user_id, course_id):
    login(client, user_id)
    url = f"/courses/{course_id}/attendance"
    form = attendance_form(qtd_classes="2", absences="2", action="noclass")

    client.post(url, data=form)
    assert get_attendances(course_id) == {TEST_DAY: (0, 0)}

# botao "limpar" deve apagar o registro do dia
def test_mark_attendance_clear(client, user_id, course_id):
    set_attendance(course_id, TEST_DAY, 2, 1)  # salva uma presenca para depois limpar
    login(client, user_id)
    url = f"/courses/{course_id}/attendance"

    with client:
        client.post(url, data=attendance_form(action="clear"))
        assert get_flashed_messages(with_categories=True) == [("success", "Attendance cleared for this day")]

    assert get_attendances(course_id) == {}

# data em formato errado deve avisar com "error" e nao salvar nada
def test_mark_attendance_invalid_date(client, user_id, course_id):
    login(client, user_id)
    url = f"/courses/{course_id}/attendance"

    with client:
        client.post(url, data=attendance_form(day="not_a_date"))
        assert get_flashed_messages(with_categories=True) == [("error", "Please fill in all fields with valid values")]

    assert get_attendances(course_id) == {}

# dia fora do periodo da materia deve avisar com "error" e nao salvar nada
def test_mark_attendance_outside_period(client, user_id, course_id):
    login(client, user_id)
    url = f"/courses/{course_id}/attendance"

    with client:
        client.post(url, data=attendance_form(day="2026-07-01"))  # um dia depois do fim da materia
        assert get_flashed_messages(with_categories=True) == [("error", "Date is outside the course period")]

    assert get_attendances(course_id) == {}

# mais faltas do que aulas deve avisar com "error" e nao salvar nada
def test_mark_attendance_too_many_absences(client, user_id, course_id):
    login(client, user_id)
    url = f"/courses/{course_id}/attendance"
    form = attendance_form(qtd_classes="2", absences="3")  # 3 faltas em 2 aulas

    with client:
        client.post(url, data=form)
        assert get_flashed_messages(with_categories=True) == [("error", "Number of absences must be between 0 and number of classes")]

    assert get_attendances(course_id) == {}

# um usuario nao pode marcar presenca na materia de outro
def test_mark_attendance_other_user(client, user_id, other_course_id):
    login(client, user_id)
    url = f"/courses/{other_course_id}/attendance"

    with client:
        client.post(url, data=attendance_form())
        assert get_flashed_messages(with_categories=True) == [("error", "Course not found")]

    assert get_attendances(other_course_id) == {}
