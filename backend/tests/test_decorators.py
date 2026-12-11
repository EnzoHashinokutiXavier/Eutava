import pytest
from flask import Flask
from app.decorators import login_required

# Creates a "fake" Flask app inside the fixture, with routes declared inside it, to test login_required alone without a database
# The client and login fixtures in this file have the same name as the ones in conftest.py; pytest uses the ones in this file instead of the others

# minimal Flask app just for the tests, without a database
@pytest.fixture
def app():
    app = Flask(__name__)
    app.secret_key = "test_secret"  # flash and session need secret_key

    # simulation of a protected route and a login route to test the decorator
    # needs a "login" route because the decorator redirects with url_for("login")
    @app.route("/login")
    def login():
        return "login page"

    @app.route("/protected")
    @login_required
    def protected():
        return "protected page"

    return app # returns the minimal Flask app for the tests

# AI usage: identified which tests could be done, helped to learn how to correctly implement the unit tests and reviewed the code identifying flaws

# function to create a Flask test client, which simulates HTTP requests to the application
@pytest.fixture
def client(app):
    return app.test_client()

# simulate a logged-in user
def login(client, user_id=1):
    # simulates a user's login by adding user_id to the test client's session
    with client.session_transaction() as sess:
        sess["user_id"] = user_id

# redirect to the login page when logged out
def test_redirects_when_not_logged_in(client):
    # simulates a GET request to the protected route and checks whether the response is a redirect to the login page
    response = client.get("/protected")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")

# the original view must run normally when the user is logged in
def test_allows_access_when_logged_in(client):
    login(client)
    response = client.get("/protected")
    assert response.status_code == 200 # checks whether the request was successful
    assert response.data == b"protected page"  # b"protected page" is the return of the protected route, not of the login route
