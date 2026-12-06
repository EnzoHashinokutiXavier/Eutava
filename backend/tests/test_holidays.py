import pytest
from datetime import date
from flask import get_flashed_messages
from app.models import add_holiday, get_holidays, create_user
from conftest import login, TEST_HASH, TEST_OTHER_EMAIL

# teste das rotas de holidays.py
# as fixtures user_id e client (e a limpeza do banco) ficam no conftest.py

# uso de ia : ajudou a escolher quais casos testar nas rotas (datas invalidas, sobreposicao, usuario errado)

# feriado para teste
TEST_HOLIDAY_DESC = "test_holiday"
TEST_HOLIDAY_START = date(2026, 4, 20)
TEST_HOLIDAY_END = date(2026, 4, 22)

# segundo usuario, usado para testar que um usuario nao apaga feriado de outro
TEST_OTHER_NAME = "test_other_user"


# cria um feriado para o usuario de teste, removido junto com o usuario ON DELETE CASCADE
@pytest.fixture
def holiday_id(user_id):
    return add_holiday(TEST_HOLIDAY_START, TEST_HOLIDAY_END, TEST_HOLIDAY_DESC, user_id)

# cria um segundo usuario com um feriado dele
@pytest.fixture
def other_holiday_id(user_id):
    other_id = create_user(TEST_OTHER_NAME, TEST_OTHER_EMAIL, TEST_HASH)
    return add_holiday(TEST_HOLIDAY_START, TEST_HOLIDAY_END, "other_holiday", other_id)

# monta o formulario de cadastro, os testes so mudam o campo que interessa
# as datas vao como texto "AAAA-MM-DD", igual o input type="date" do navegador manda
def holiday_form(description=TEST_HOLIDAY_DESC, start=TEST_HOLIDAY_START.isoformat(), end=TEST_HOLIDAY_END.isoformat()):
    return {"description": description, "start_date": start, "end_date": end}



# sem login deve redirecionar para a pagina de login
def test_list_holidays_not_logged_in(client):
    response = client.get("/holidays/")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")

# com login a pagina deve abrir e mostrar a descricao do feriado do usuario
def test_list_holidays(client, user_id, holiday_id):
    login(client, user_id)
    response = client.get("/holidays/")
    assert response.status_code == 200
    assert TEST_HOLIDAY_DESC.encode() in response.data 
    # response.data é bytes, por isso o encode()

# a pagina nao deve mostrar feriados de outro usuario
def test_list_holidays_other_user(client, user_id, other_holiday_id):
    login(client, user_id)
    response = client.get("/holidays/")
    assert b"other_holiday" not in response.data



# com dados validos deve salvar no banco, avisar com "success" e voltar para a lista
def test_create_holiday(client, user_id):
    login(client, user_id)
    with client:
        response = client.post("/holidays/", data=holiday_form())
        assert response.status_code == 302
        assert response.headers["Location"].endswith("/holidays/")
        assert get_flashed_messages(with_categories=True) == [("success", "Holiday added")]

    # confere se o feriado foi salvo no banco do jeito certo
    holidays = get_holidays(user_id)
    assert len(holidays) == 1
    assert holidays[0][1:] == (TEST_HOLIDAY_START, TEST_HOLIDAY_END, TEST_HOLIDAY_DESC) 
    # [1:] pula o holiday_id

# sem data final o feriado deve ser de um dia so (fim = inicio)
def test_create_holiday_one_day(client, user_id):
    login(client, user_id)
    client.post("/holidays/", data=holiday_form(end=""))
    holidays = get_holidays(user_id)
    assert holidays[0][1] == TEST_HOLIDAY_START
    assert holidays[0][2] == TEST_HOLIDAY_START

# descricao com espacos em volta deve ser salva sem os espacos
def test_create_holiday_strips_description(client, user_id):
    login(client, user_id)
    client.post("/holidays/", data=holiday_form(description="  Carnaval  "))
    assert get_holidays(user_id)[0][3] == "Carnaval"

# sem descricao deve dar erro 400 e nao salvar nada
def test_create_holiday_empty_description(client, user_id):
    login(client, user_id)
    with client:
        response = client.post("/holidays/", data=holiday_form(description="   ")) # so espacos conta como vazio
        assert response.status_code == 400
        assert get_flashed_messages(with_categories=True) == [("error", "Please enter a description")]
    assert get_holidays(user_id) == []

# data inicial vazia ou em formato errado deve dar erro 400 e nao salvar nada
def test_create_holiday_invalid_date(client, user_id):
    login(client, user_id)
    # testa os dois jeitos de mandar uma data invalida
    for bad_start in ["", "not_a_date"]:
        with client:
            response = client.post("/holidays/", data=holiday_form(start=bad_start))
            assert response.status_code == 400
            assert get_flashed_messages(with_categories=True) == [("error", "Please fill in all fields with valid values")]
    assert get_holidays(user_id) == []

# data final antes da inicial deve dar erro 400 e nao salvar nada
def test_create_holiday_end_before_start(client, user_id):
    login(client, user_id)
    with client:
        # inverte as datas de proposito
        response = client.post("/holidays/", data=holiday_form(start=TEST_HOLIDAY_END.isoformat(), end=TEST_HOLIDAY_START.isoformat()))
        assert response.status_code == 400
        assert get_flashed_messages(with_categories=True) == [("error", "End date must be after start date")]
    assert get_holidays(user_id) == []

# feriado em cima de outro que ja existe deve dar erro 400 e manter so o primeiro
def test_create_holiday_overlap(client, user_id, holiday_id):
    login(client, user_id)
    with client:
        # 21/04 fica dentro do feriado da fixture (20/04 a 22/04)
        response = client.post("/holidays/", data=holiday_form(description="overlap", start="2026-04-21", end="2026-04-25"))
        assert response.status_code == 400
        assert get_flashed_messages(with_categories=True) == [("error", "There is already a holiday on one of these days")]
    assert len(get_holidays(user_id)) == 1

# quando da erro o que o usuario digitou deve continuar no formulario
def test_create_holiday_keeps_form_data(client, user_id):
    login(client, user_id)
    response = client.post("/holidays/", data=holiday_form(description="Carnaval", start=""))
    assert b'value="Carnaval"' in response.data

# sem login nao deve salvar nada
def test_create_holiday_not_logged_in(client, user_id):
    response = client.post("/holidays/", data=holiday_form())
    assert response.status_code == 302
    assert get_holidays(user_id) == []



# deve apagar o feriado, avisar com "success" e voltar para a lista
def test_remove_holiday(client, user_id, holiday_id):
    login(client, user_id)
    with client:
        response = client.post(f"/holidays/{holiday_id}/delete")
        assert response.status_code == 302
        assert response.headers["Location"].endswith("/holidays/")
        assert get_flashed_messages(with_categories=True) == [("success", "Holiday removed")]
    assert get_holidays(user_id) == []

# feriado que nao existe deve avisar com "error"
def test_remove_holiday_nonexistent(client, user_id):
    login(client, user_id)
    with client:
        client.post("/holidays/999999/delete")
        assert get_flashed_messages(with_categories=True) == [("error", "Holiday not found")]

# um usuario nao pode apagar feriado de outro, deve responder como se nao existisse
def test_remove_holiday_other_user(client, user_id, other_holiday_id):
    login(client, user_id)
    with client:
        client.post(f"/holidays/{other_holiday_id}/delete")
        assert get_flashed_messages(with_categories=True) == [("error", "Holiday not found")]

# GET nao deve apagar nada, a rota so aceita POST
def test_remove_holiday_get_not_allowed(client, user_id, holiday_id):
    login(client, user_id)
    response = client.get(f"/holidays/{holiday_id}/delete")
    assert response.status_code == 405 # 405 = metodo nao permitido
    assert len(get_holidays(user_id)) == 1
