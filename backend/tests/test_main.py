import pytest
from flask import get_flashed_messages
from app.models import create_user, get_user, get_user_hash, get_user_info, update_user_hash, update_user_email, delete_user
from app.security import hash_password, verify_password
from conftest import login, TEST_NAME, TEST_EMAIL, TEST_HASH, TEST_OTHER_NAME, TEST_VALID_EMAIL, TEST_COURSE_NAME
 
# the user_id, course_id and client fixtures (and the database cleanup) are in conftest.py

# AI usage: helped choose which cases to test in the account routes, also helped with code examples for what I had difficulty implementing


# password used in the login and account tests
TEST_PASSWORD = "test_password"
TEST_NEW_PASSWORD = "new_test_password"


# the user_id from conftest has a fake hash ("test_hash"), which never matches any password; this fixture replaces it with the real hash of TEST_PASSWORD, to be able to test login and password
@pytest.fixture
def user_with_password(user_id):
    update_user_hash(user_id, hash_password(TEST_PASSWORD))
    return user_id

# builds the registration form; the tests only change the field that matters
def register_form(name=TEST_NAME, email=TEST_VALID_EMAIL, password=TEST_PASSWORD):
    return {"name": name, "email": email, "password": password}

# builds the password change form
def password_form(current=TEST_PASSWORD, new=TEST_NEW_PASSWORD, confirm=TEST_NEW_PASSWORD):
    return {"current_password": current, "new_password": new, "confirm_password": confirm}



# with login the home must open, welcome the user by name and list the user's course
def test_home(client, user_id, course_id):
    login(client, user_id)
    response = client.get("/")
    assert response.status_code == 200
    assert TEST_NAME.encode() in response.data
    assert TEST_COURSE_NAME.encode() in response.data  # appears in the "All courses" card

# whoever is already logged in and opens /login must go back to the home with "info"
def test_login_form_already_logged_in(client, user_id):
    login(client, user_id)
    with client:
        response = client.get("/login")
        assert response.status_code == 302
        assert response.headers["Location"] == "/" 
        assert get_flashed_messages(with_categories=True) == [("info", "You're already logged in!")]

# correct email and password must store the user in the session and go to the home
def test_login(client, user_with_password):
    response = client.post("/login", data={"email": TEST_EMAIL, "password": TEST_PASSWORD})
    assert response.status_code == 302
    assert response.headers["Location"] == "/"

    # checks what was stored in the session
    with client.session_transaction() as sess:
        assert sess["user_id"] == user_with_password
        assert sess["user"] == TEST_NAME

# the email must work even with spaces and uppercase letters (the route uses strip and lower)
def test_login_email_uppercase(client, user_with_password):
    response = client.post("/login", data={"email": f"  {TEST_EMAIL.upper()}  ", "password": TEST_PASSWORD})
    assert response.status_code == 302
    assert response.headers["Location"] == "/"
# AI usage: before, "email:" was "email": "  TEST_EMAIL  ". The AI identified that the test only worked because the constant's value is "test_email", which by coincidence is its own name in lowercase. If TEST_EMAIL were changed in conftest.py, it would break

# empty field must give a 400 error
def test_login_empty_fields(client):
    with client:
        response = client.post("/login", data={"email": "", "password": ""})
        assert response.status_code == 400
        assert get_flashed_messages(with_categories=True) == [("error", "Please fill in all fields")]

# wrong password must give a 401 error and not log in
def test_login_wrong_password(client, user_with_password):
    with client:
        response = client.post("/login", data={"email": TEST_EMAIL, "password": "wrong_password"})
        assert response.status_code == 401  # 401 = unauthorized
        assert get_flashed_messages(with_categories=True) == [("error", "Invalid email or password")]

    with client.session_transaction() as sess:
        assert "user_id" not in sess



# with valid data it must create the user, notify with "success" and go to the login
# user_id is used only so the conftest cleanup removes the user created here
def test_register(client, user_id):
    with client:
        response = client.post("/register", data=register_form())
        assert response.status_code == 302
        assert response.headers["Location"].endswith("/login")
        assert get_flashed_messages(with_categories=True) == [("success", "Account created")]

    # checks whether the user was saved to the database
    user = get_user(TEST_VALID_EMAIL)
    assert user is not None
    assert user[1] == TEST_NAME  # user is (id, name, hash)
    hashed = user[2]
    # the password cannot be saved as text, only its hash
    assert hashed != TEST_PASSWORD
    assert verify_password(hashed, TEST_PASSWORD) is True

# empty field must give a 400 error and create nothing
def test_register_empty_fields(client):
    with client:
        response = client.post("/register", data=register_form(name="   "))  # only spaces counts as empty
        assert response.status_code == 400
        assert get_flashed_messages(with_categories=True) == [("error", "Please fill in all fields")]

    assert get_user(TEST_VALID_EMAIL) is None

# email without an email format must give a 400 error and create nothing
def test_register_invalid_email(client):
    with client:
        response = client.post("/register", data=register_form(email="not_an_email"))
        assert response.status_code == 400
        assert get_flashed_messages(with_categories=True) == [("error", "Please enter a valid email address")]

    assert get_user("not_an_email") is None

# password with fewer than 8 characters must give a 400 error and create nothing
def test_register_short_password(client):
    with client:
        response = client.post("/register", data=register_form(password="1234567"))  # 7 characters
        assert response.status_code == 400
        assert get_flashed_messages(with_categories=True) == [("error", "Password must be at least 8 characters long")]

    assert get_user(TEST_VALID_EMAIL) is None

# already registered email must give a 409 error and keep only the old account
def test_register_duplicate_email(client, user_id):
    old_id = create_user(TEST_OTHER_NAME, TEST_VALID_EMAIL, TEST_HASH)  # an account with the email already exists

    with client:
        response = client.post("/register", data=register_form())
        assert response.status_code == 409  # 409 = conflict
        assert get_flashed_messages(with_categories=True) == [("error", "This email is already registered")]

    assert get_user(TEST_VALID_EMAIL)[0] == old_id  # it is still the old account



# logged in: must clear the session, notify with "info" and go to the login
def test_logout(client, user_id):
    login(client, user_id)
    with client:
        response = client.get("/logout")
        assert response.status_code == 302
        assert response.headers["Location"].endswith("/login")
        assert get_flashed_messages(with_categories=True) == [("info", "Logged out successfully!")]

    with client.session_transaction() as sess:
        assert "user_id" not in sess



# the settings page must show the current name and email
def test_settings(client, user_id):
    login(client, user_id)
    response = client.get("/account/settings")
    assert response.status_code == 200
    assert TEST_NAME.encode() in response.data
    assert TEST_EMAIL.encode() in response.data

# the session of a user that was deleted from the database must be cleared and go back to the login
def test_settings_deleted_user(client, user_id):
    login(client, user_id)
    delete_user(user_id)  # the account is gone, but the session cookie remains

    with client:
        response = client.get("/account/settings")
        assert response.headers["Location"].endswith("/login")
        assert get_flashed_messages(with_categories=True) == [("error", "Your session is no longer valid, please log in again")]

    with client.session_transaction() as sess:
        assert "user_id" not in sess



# correct current password and valid new one must change the password and go back to settings
def test_change_password(client, user_with_password):
    login(client, user_with_password)
    with client:
        response = client.post("/account/password", data=password_form())
        assert response.headers["Location"].endswith("/account/settings")
        assert get_flashed_messages(with_categories=True) == [("success", "Password changed successfully")]

    # the new password becomes valid and the old one does not
    hashed = get_user_hash(user_with_password)
    assert verify_password(hashed, TEST_NEW_PASSWORD) is True
    assert verify_password(hashed, TEST_PASSWORD) is False

# empty field must notify with "error"
def test_change_password_empty_current(client, user_with_password):
    login(client, user_with_password)
    with client:
        client.post("/account/password", data=password_form(current=""))
        assert get_flashed_messages(with_categories=True) == [("error", "Please enter the current password")]

# wrong current password must notify and not change it
def test_change_password_wrong_current(client, user_with_password):
    login(client, user_with_password)
    with client:
        client.post("/account/password", data=password_form(current="wrong_password"))
        assert get_flashed_messages(with_categories=True) == [("error", "Current password is incorrect")]

    # the old password is still valid
    assert verify_password(get_user_hash(user_with_password), TEST_PASSWORD) is True

# new password with fewer than 8 characters must notify
def test_change_password_short(client, user_with_password):
    login(client, user_with_password)
    with client:
        client.post("/account/password", data=password_form(new="1234567", confirm="1234567"))
        assert get_flashed_messages(with_categories=True) == [("error", "Password must be at least 8 characters long")]

# confirmation different from the new password must notify
def test_change_password_not_match(client, user_with_password):
    login(client, user_with_password)
    with client:
        client.post("/account/password", data=password_form(confirm="other_password"))
        assert get_flashed_messages(with_categories=True) == [("error", "Passwords do not match")]

# new password equal to the current one must notify
def test_change_password_same_as_current(client, user_with_password):
    login(client, user_with_password)
    with client:
        client.post("/account/password", data=password_form(new=TEST_PASSWORD, confirm=TEST_PASSWORD))
        assert get_flashed_messages(with_categories=True) == [("error", "New password must be different from the current one")]



# must change the name in the database and in the session (the home shows the name from the session)
def test_change_name(client, user_id):
    login(client, user_id)
    with client:
        response = client.post("/account/name", data={"name": "new_name"})
        assert response.headers["Location"].endswith("/account/settings")
        assert get_flashed_messages(with_categories=True) == [("success", "Name changed successfully")]

    assert get_user_info(user_id) == ("new_name", TEST_EMAIL)
    with client.session_transaction() as sess:
        assert sess["user"] == "new_name"

# empty name must notify and not change it
def test_change_name_empty(client, user_id):
    login(client, user_id)
    with client:
        client.post("/account/name", data={"name": "   "})
        assert get_flashed_messages(with_categories=True) == [("error", "Please enter your name")]

    assert get_user_info(user_id) == (TEST_NAME, TEST_EMAIL)



# correct password and valid email must change the email and go back to settings
def test_change_email(client, user_with_password):
    login(client, user_with_password)
    with client:
        response = client.post("/account/email", data={"email": TEST_VALID_EMAIL, "password": TEST_PASSWORD})
        assert response.headers["Location"].endswith("/account/settings")
        assert get_flashed_messages(with_categories=True) == [("success", "Email changed successfully")]

    assert get_user_info(user_with_password) == (TEST_NAME, TEST_VALID_EMAIL)

# wrong password must notify and not change the email
def test_change_email_wrong_password(client, user_with_password):
    login(client, user_with_password)
    with client:
        client.post("/account/email", data={"email": TEST_VALID_EMAIL, "password": "wrong_password"})
        assert get_flashed_messages(with_categories=True) == [("error", "Incorrect password")]

    assert get_user_info(user_with_password) == (TEST_NAME, TEST_EMAIL)

# email without an email format must notify and not change it
def test_change_email_invalid(client, user_with_password):
    login(client, user_with_password)
    with client:
        client.post("/account/email", data={"email": "not_an_email", "password": TEST_PASSWORD})
        assert get_flashed_messages(with_categories=True) == [("error", "Please enter a valid email address")]

    assert get_user_info(user_with_password) == (TEST_NAME, TEST_EMAIL)

# email equal to the current one must notify
def test_change_email_same_as_current(client, user_with_password):
    update_user_email(user_with_password, TEST_VALID_EMAIL)  # leaves the user with a valid email
    login(client, user_with_password)
    with client:
        client.post("/account/email", data={"email": TEST_VALID_EMAIL, "password": TEST_PASSWORD})
        assert get_flashed_messages(with_categories=True) == [("error", "New email must be different from the current one")]

# another account's email must notify and not change it
def test_change_email_duplicate(client, user_with_password):
    create_user(TEST_OTHER_NAME, TEST_VALID_EMAIL, TEST_HASH)  # another account already uses the email
    login(client, user_with_password)
    with client:
        client.post("/account/email", data={"email": TEST_VALID_EMAIL, "password": TEST_PASSWORD})
        assert get_flashed_messages(with_categories=True) == [("error", "This email is already registered")]

    assert get_user_info(user_with_password) == (TEST_NAME, TEST_EMAIL)



# correct password must delete the account, clear the session and go to the login
def test_delete_account(client, user_with_password):
    login(client, user_with_password)
    with client:
        response = client.post("/account/delete", data={"password": TEST_PASSWORD})
        assert response.headers["Location"].endswith("/login")
        assert get_flashed_messages(with_categories=True) == [("info", "Your account was deleted")]

    assert get_user(TEST_EMAIL) is None  # the account no longer exists
    with client.session_transaction() as sess:
        assert "user_id" not in sess

# wrong password must notify and not delete
def test_delete_account_wrong_password(client, user_with_password):
    login(client, user_with_password)
    with client:
        client.post("/account/delete", data={"password": "wrong_password"})
        assert get_flashed_messages(with_categories=True) == [("error", "Incorrect password")]

    assert get_user(TEST_EMAIL) is not None

