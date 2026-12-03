import pytest
from flask import Flask, get_flashed_messages
from app.decorators import login_required


# app Flask mínimo só para os testes, sem banco de dados
@pytest.fixture
def app():
    app = Flask(__name__)
    app.secret_key = "test_secret"  # flash e session precisam de secret_key

    # simulaçãO de rotas protegidas e rota de login para testar o decorator
    # precisa de uma rota "login" porque o decorator redireciona com url_for("login")
    @app.route("/login")
    def login():
        return "login page"

    @app.route("/protected")
    @login_required
    def protected():
        return "protected page"

    @app.route("/items/<int:item_id>")
    @login_required
    def item(item_id):
        return f"item {item_id}"

    return app # retorna o app Flask mínimo para os testes

# uso de ia : identificou quais testes poderiam ser feitos e auxiliou a aprender como implementar corretamente os testes unitários e revisou o código identificando falhas

# função para criar um cliente de teste do Flask, que simula requisições HTTP para a aplicação
@pytest.fixture
def client(app):
    return app.test_client()

# simular usuário logado
def login(client, user_id=1):
    # simula o login de um usuário, adicionando user_id na sessão do cliente de teste
    with client.session_transaction() as sess:
        sess["user_id"] = user_id

# redirecionar para a página de login quando estiver deslogado
def test_redirects_when_not_logged_in(client):
    # simula uma requisição GET para a rota protegida e verifica se a resposta é um redirecionamento para a página de login
    response = client.get("/protected")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")

# a view original não pode ser executada quando o usuário não está logado
def test_view_not_called_when_not_logged_in(client):
    # simula uma requisição GET para a rota protegida e verifica se a resposta é a página de login, confirmando que a view original não foi chamada
    response = client.get("/protected", follow_redirects=True)
    assert response.data == b"login page" # b"login page" é o retorno da rota de login, não da rota protegida

# mostrar a mensagem de aviso com categoria "info" quando o usuário não está logado
def test_flash_message_when_not_logged_in(client):
    # simula uma requisição GET para a rota protegida e verifica se a mensagem flash foi adicionada à sessão
    with client:
        client.get("/protected")
        assert get_flashed_messages(with_categories=True) == [("info", "You're not logged in!")]

# a view original deve ser executada normalmente quando o usuário está logado
def test_allows_access_when_logged_in(client):
    # com login, a view original deve receber os argumentos da rota corretamente
    login(client)
    response = client.get("/protected")
    assert response.status_code == 200 # verifica se a requisição foi bem sucedida
    assert response.data == b"protected page"  # b"protected page" é o retorno da rota protegida, não da rota de login

# não deve aparecer mensagem de aviso quando o usuário está logado
def test_no_flash_message_when_logged_in(client):
    # com login, a view original deve receber os argumentos da rota corretamente
    login(client)
    # simula uma requisição GET para a rota protegida e verifica se não há mensagens flash
    with client:
        client.get("/protected")
        assert get_flashed_messages() == []

# os argumentos da rota (ex: <int:item_id>) devem chegar até a view original
def test_passes_route_arguments(client):
    # com login, a view original deve receber os argumentos da rota corretamente
    login(client)
    # simula uma requisição GET para a rota /items/42, que tem um argumento item_id=42, e verifica se a view original recebe esse argumento corretamente
    response = client.get("/items/42")
    assert response.data == b"item 42" # b"item 42" é o retorno da rota protegida, que confirma que o argumento item_id foi passado corretamente para a view original

# @wraps deve manter o nome original da função (senão o url_for quebra)
def test_keeps_function_name():
    # cria uma função de teste e aplica o decorator login_required, depois verifica se o nome da função decorada é o mesmo da função original
    def my_view():
        pass
    decorated = login_required(my_view)
    assert decorated.__name__ == "my_view" # verifica se o nome da função decorada é o mesmo da função original
    assert decorated.__wrapped__ is my_view # verifica se a função original está acessível através do atributo __wrapped__ da função decorada

# duas rotas com o decorator não podem gerar conflito de endpoint
def test_endpoints_keep_original_names(app):
    # verifica se as rotas protegidas estão registradas com os nomes originais das funções, sem conflito
    assert "protected" in app.view_functions
    assert "item" in app.view_functions
