import pytest
from flask import Flask
from app.decorators import login_required

# Cria um app Flask "falso" dentro da fixture com rotas declaradas dentro para testar login_required sozinho sem banco
# As fixtures client e login deste arquivo têm o mesmo nome das do conftest.py, pytest usa as deste arquivo no lugar das outras

# app Flask mínimo só para os testes, sem banco de dados
@pytest.fixture
def app():
    app = Flask(__name__)
    app.secret_key = "test_secret"  # flash e session precisam de secret_key

    # simulaçãO de rota protegida e rota de login para testar o decorator
    # precisa de uma rota "login" porque o decorator redireciona com url_for("login")
    @app.route("/login")
    def login():
        return "login page"

    @app.route("/protected")
    @login_required
    def protected():
        return "protected page"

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

# a view original deve ser executada normalmente quando o usuário está logado
def test_allows_access_when_logged_in(client):
    login(client)
    response = client.get("/protected")
    assert response.status_code == 200 # verifica se a requisição foi bem sucedida
    assert response.data == b"protected page"  # b"protected page" é o retorno da rota protegida, não da rota de login
