import pytest
from flask import get_flashed_messages
from app.models import create_user, get_user, get_user_hash, get_user_info, update_user_hash, update_user_email, delete_user
from app.security import hash_password, verify_password
from conftest import login, TEST_NAME, TEST_EMAIL, TEST_HASH, TEST_OTHER_NAME, TEST_VALID_EMAIL, TEST_COURSE_NAME
 
# as fixtures user_id, course_id e client (e a limpeza do banco) ficam no conftest.py

# uso de ia : ajudou a escolher quais casos testar nas rotas da conta, tambem ajudou com exemplos de código para o que tive dificuldade de implementar


# senha usada nos testes de login e da conta
TEST_PASSWORD = "test_password"
TEST_NEW_PASSWORD = "new_test_password"


# o user_id do conftest tem um hash falso ("test_hash"), que nunca bate com nenhuma senha, essa fixture troca pelo hash de verdade de TEST_PASSWORD, para conseguir testar login e senha
@pytest.fixture
def user_with_password(user_id):
    update_user_hash(user_id, hash_password(TEST_PASSWORD))
    return user_id

# monta o formulario de cadastro, os testes so mudam o campo que interessa
def register_form(name=TEST_NAME, email=TEST_VALID_EMAIL, password=TEST_PASSWORD):
    return {"name": name, "email": email, "password": password}

# monta o formulario de troca de senha
def password_form(current=TEST_PASSWORD, new=TEST_NEW_PASSWORD, confirm=TEST_NEW_PASSWORD):
    return {"current_password": current, "new_password": new, "confirm_password": confirm}



# com login a home deve abrir, dar boas vindas com o nome e listar a materia do usuario
def test_home(client, user_id, course_id):
    login(client, user_id)
    response = client.get("/")
    assert response.status_code == 200
    assert TEST_NAME.encode() in response.data
    assert TEST_COURSE_NAME.encode() in response.data  # aparece no card "All courses"

# quem ja esta logado e abre /login deve voltar para a home com "info"
def test_login_form_already_logged_in(client, user_id):
    login(client, user_id)
    with client:
        response = client.get("/login")
        assert response.status_code == 302
        assert response.headers["Location"] == "/" 
        assert get_flashed_messages(with_categories=True) == [("info", "You're already logged in!")]

# email e senha certos devem guardar o usuario na sessao e ir para a home
def test_login(client, user_with_password):
    response = client.post("/login", data={"email": TEST_EMAIL, "password": TEST_PASSWORD})
    assert response.status_code == 302
    assert response.headers["Location"] == "/"

    # confere o que ficou guardado na sessao
    with client.session_transaction() as sessao:
        assert sessao["user_id"] == user_with_password
        assert sessao["user"] == TEST_NAME

# o email deve funcionar mesmo com espacos e letras maiusculas (a rota usa strip e lower)
def test_login_email_uppercase(client, user_with_password):
    response = client.post("/login", data={"email": f"  {TEST_EMAIL.upper()}  ", "password": TEST_PASSWORD})
    assert response.status_code == 302
    assert response.headers["Location"] == "/"
# uso de ia : antes "email:" estava "email": "  TEST_EMAIL  ". A IA identificou que o teste só funcionava porque o valor da constante é "test_email", que por coincidência é o próprio nome em minusculas. Se mudasse TEST_EMAIL no conftest.py quebraria

# campo vazio deve dar erro 400
def test_login_empty_fields(client):
    with client:
        response = client.post("/login", data={"email": "", "password": ""})
        assert response.status_code == 400
        assert get_flashed_messages(with_categories=True) == [("error", "Please fill in all fields")]

# senha errada deve dar erro 401 e nao logar
def test_login_wrong_password(client, user_with_password):
    with client:
        response = client.post("/login", data={"email": TEST_EMAIL, "password": "wrong_password"})
        assert response.status_code == 401  # 401 = nao autorizado
        assert get_flashed_messages(with_categories=True) == [("error", "Invalid email or password")]

    with client.session_transaction() as sessao:
        assert "user_id" not in sessao



# com dados validos deve criar o usuario, avisar com "success" e ir para o login
# user_id é usado so para a limpeza do conftest remover o usuario criado aqui
def test_register(client, user_id):
    with client:
        response = client.post("/register", data=register_form())
        assert response.status_code == 302
        assert response.headers["Location"].endswith("/login")
        assert get_flashed_messages(with_categories=True) == [("success", "Account created")]

    # confere se o usuario foi salvo no banco
    user = get_user(TEST_VALID_EMAIL)
    assert user is not None
    assert user[1] == TEST_NAME  # user é (id, nome, hash)
    hashed = user[2]
    # a senha nao pode ser salva como texto, so o hash dela
    assert hashed != TEST_PASSWORD
    assert verify_password(hashed, TEST_PASSWORD) is True

# campo vazio deve dar erro 400 e nao criar nada
def test_register_empty_fields(client):
    with client:
        response = client.post("/register", data=register_form(name="   "))  # so espacos conta como vazio
        assert response.status_code == 400
        assert get_flashed_messages(with_categories=True) == [("error", "Please fill in all fields")]

    assert get_user(TEST_VALID_EMAIL) is None

# email sem formato de email deve dar erro 400 e nao criar nada
def test_register_invalid_email(client):
    with client:
        response = client.post("/register", data=register_form(email="not_an_email"))
        assert response.status_code == 400
        assert get_flashed_messages(with_categories=True) == [("error", "Please enter a valid email address")]

    assert get_user("not_an_email") is None

# senha com menos de 8 caracteres deve dar erro 400 e nao criar nada
def test_register_short_password(client):
    with client:
        response = client.post("/register", data=register_form(password="1234567"))  # 7 caracteres
        assert response.status_code == 400
        assert get_flashed_messages(with_categories=True) == [("error", "Password must be at least 8 characters long")]

    assert get_user(TEST_VALID_EMAIL) is None

# email ja cadastrado deve dar erro 409 e manter so a conta antiga
def test_register_duplicate_email(client, user_id):
    old_id = create_user(TEST_OTHER_NAME, TEST_VALID_EMAIL, TEST_HASH)  # ja existe uma conta com o email

    with client:
        response = client.post("/register", data=register_form())
        assert response.status_code == 409  # 409 = conflito
        assert get_flashed_messages(with_categories=True) == [("error", "This email is already registered")]

    assert get_user(TEST_VALID_EMAIL)[0] == old_id  # continua sendo a conta antiga



# logado: deve limpar a sessao, avisar com "info" e ir para o login
def test_logout(client, user_id):
    login(client, user_id)
    with client:
        response = client.get("/logout")
        assert response.status_code == 302
        assert response.headers["Location"].endswith("/login")
        assert get_flashed_messages(with_categories=True) == [("info", "Logged out successfully!")]

    with client.session_transaction() as sessao:
        assert "user_id" not in sessao



# a pagina de configuracoes deve mostrar o nome e o email atuais
def test_settings(client, user_id):
    login(client, user_id)
    response = client.get("/account/settings")
    assert response.status_code == 200
    assert TEST_NAME.encode() in response.data
    assert TEST_EMAIL.encode() in response.data

# sessao de um usuario que foi apagado do banco deve ser limpa e voltar para o login
def test_settings_deleted_user(client, user_id):
    login(client, user_id)
    delete_user(user_id)  # a conta some, mas o cookie da sessao continua

    with client:
        response = client.get("/account/settings")
        assert response.headers["Location"].endswith("/login")
        assert get_flashed_messages(with_categories=True) == [("error", "Your session is no longer valid, please log in again")]

    with client.session_transaction() as sessao:
        assert "user_id" not in sessao



# senha atual certa e nova valida deve trocar a senha e voltar para settings
def test_change_password(client, user_with_password):
    login(client, user_with_password)
    with client:
        response = client.post("/account/password", data=password_form())
        assert response.headers["Location"].endswith("/account/settings")
        assert get_flashed_messages(with_categories=True) == [("success", "Password changed successfully")]

    # a senha nova passa a valer e a antiga nao
    hashed = get_user_hash(user_with_password)
    assert verify_password(hashed, TEST_NEW_PASSWORD) is True
    assert verify_password(hashed, TEST_PASSWORD) is False

# campo vazio deve avisar com "error"
def test_change_password_empty_current(client, user_with_password):
    login(client, user_with_password)
    with client:
        client.post("/account/password", data=password_form(current=""))
        assert get_flashed_messages(with_categories=True) == [("error", "Please enter the current password")]

# senha atual errada deve avisar e nao trocar
def test_change_password_wrong_current(client, user_with_password):
    login(client, user_with_password)
    with client:
        client.post("/account/password", data=password_form(current="wrong_password"))
        assert get_flashed_messages(with_categories=True) == [("error", "Current password is incorrect")]

    # a senha antiga continua valendo
    assert verify_password(get_user_hash(user_with_password), TEST_PASSWORD) is True

# senha nova com menos de 8 caracteres deve avisar
def test_change_password_short(client, user_with_password):
    login(client, user_with_password)
    with client:
        client.post("/account/password", data=password_form(new="1234567", confirm="1234567"))
        assert get_flashed_messages(with_categories=True) == [("error", "Password must be at least 8 characters long")]

# confirmacao diferente da senha nova deve avisar
def test_change_password_not_match(client, user_with_password):
    login(client, user_with_password)
    with client:
        client.post("/account/password", data=password_form(confirm="other_password"))
        assert get_flashed_messages(with_categories=True) == [("error", "Passwords do not match")]

# senha nova igual a atual deve avisar
def test_change_password_same_as_current(client, user_with_password):
    login(client, user_with_password)
    with client:
        client.post("/account/password", data=password_form(new=TEST_PASSWORD, confirm=TEST_PASSWORD))
        assert get_flashed_messages(with_categories=True) == [("error", "New password must be different from the current one")]



# deve trocar o nome no banco e na sessao (a home mostra o nome da sessao)
def test_change_name(client, user_id):
    login(client, user_id)
    with client:
        response = client.post("/account/name", data={"name": "new_name"})
        assert response.headers["Location"].endswith("/account/settings")
        assert get_flashed_messages(with_categories=True) == [("success", "Name changed successfully")]

    assert get_user_info(user_id) == ("new_name", TEST_EMAIL)
    with client.session_transaction() as sessao:
        assert sessao["user"] == "new_name"

# nome vazio deve avisar e nao trocar
def test_change_name_empty(client, user_id):
    login(client, user_id)
    with client:
        client.post("/account/name", data={"name": "   "})
        assert get_flashed_messages(with_categories=True) == [("error", "Please enter your name")]

    assert get_user_info(user_id) == (TEST_NAME, TEST_EMAIL)



# senha certa e email valido deve trocar o email e voltar para settings
def test_change_email(client, user_with_password):
    login(client, user_with_password)
    with client:
        response = client.post("/account/email", data={"email": TEST_VALID_EMAIL, "password": TEST_PASSWORD})
        assert response.headers["Location"].endswith("/account/settings")
        assert get_flashed_messages(with_categories=True) == [("success", "Email changed successfully")]

    assert get_user_info(user_with_password) == (TEST_NAME, TEST_VALID_EMAIL)

# senha errada deve avisar e nao trocar o email
def test_change_email_wrong_password(client, user_with_password):
    login(client, user_with_password)
    with client:
        client.post("/account/email", data={"email": TEST_VALID_EMAIL, "password": "wrong_password"})
        assert get_flashed_messages(with_categories=True) == [("error", "Incorrect password")]

    assert get_user_info(user_with_password) == (TEST_NAME, TEST_EMAIL)

# email sem formato de email deve avisar e nao trocar
def test_change_email_invalid(client, user_with_password):
    login(client, user_with_password)
    with client:
        client.post("/account/email", data={"email": "not_an_email", "password": TEST_PASSWORD})
        assert get_flashed_messages(with_categories=True) == [("error", "Please enter a valid email address")]

    assert get_user_info(user_with_password) == (TEST_NAME, TEST_EMAIL)

# email igual ao atual deve avisar
def test_change_email_same_as_current(client, user_with_password):
    update_user_email(user_with_password, TEST_VALID_EMAIL)  # deixa o usuario com um email valido
    login(client, user_with_password)
    with client:
        client.post("/account/email", data={"email": TEST_VALID_EMAIL, "password": TEST_PASSWORD})
        assert get_flashed_messages(with_categories=True) == [("error", "New email must be different from the current one")]

# email de outra conta deve avisar e nao trocar
def test_change_email_duplicate(client, user_with_password):
    create_user(TEST_OTHER_NAME, TEST_VALID_EMAIL, TEST_HASH)  # outra conta ja usa o email
    login(client, user_with_password)
    with client:
        client.post("/account/email", data={"email": TEST_VALID_EMAIL, "password": TEST_PASSWORD})
        assert get_flashed_messages(with_categories=True) == [("error", "This email is already registered")]

    assert get_user_info(user_with_password) == (TEST_NAME, TEST_EMAIL)



# senha certa deve apagar a conta, limpar a sessao e ir para o login
def test_delete_account(client, user_with_password):
    login(client, user_with_password)
    with client:
        response = client.post("/account/delete", data={"password": TEST_PASSWORD})
        assert response.headers["Location"].endswith("/login")
        assert get_flashed_messages(with_categories=True) == [("info", "Your account was deleted")]

    assert get_user(TEST_EMAIL) is None  # a conta nao existe mais
    with client.session_transaction() as sessao:
        assert "user_id" not in sessao

# senha errada deve avisar e nao apagar
def test_delete_account_wrong_password(client, user_with_password):
    login(client, user_with_password)
    with client:
        client.post("/account/delete", data={"password": "wrong_password"})
        assert get_flashed_messages(with_categories=True) == [("error", "Incorrect password")]

    assert get_user(TEST_EMAIL) is not None

