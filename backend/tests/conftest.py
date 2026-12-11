import pytest
from datetime import date
from app.models import create_user, get_user, delete_user, create_course, add_holiday
from app.main import app as flask_app  # "as flask_app" so it is not confused with the "app" folder

# AI usage: the program was not running because of the conflict with the app import. The AI showed how to rename an import to avoid a conflict with the name of the "app" folder.

#  the three route files will need the same fixtures, which I gathered here

# client using the real app from main.py, with WTF_CSRF_ENABLED False because POST fails due to CSRFProtect.
# user_id and course_id were moved from test_models.py to here.
# a login(client, user_id) helper similar to the one in test_decorators.py.

# AI usage: creating this file was recommended to centralize fixtures and helpers that are used in several test files. This avoids code duplication and makes the tests easier to maintain.

# pytest checks this file before running the tests
# the fixtures in this file can be used in any test without needing to import them

# AI usage: in a review the AI identified repeated constants in test_models.py, test_routes.py and test_holidays.py that were left over from the creation of this file, and we moved them here, so that the tests and the database cleanup always use the same values


# test user
TEST_NAME = "test_user"
TEST_EMAIL = "test_email"
TEST_HASH = "test_hash"

# second user, used to test rules between different users
TEST_OTHER_NAME = "test_other_user"

# emails that other tests also create
# remove all of them in the database cleanup
TEST_OTHER_EMAIL = "test_other_email"
TEST_NEW_EMAIL = "test_new_email"
# email in a valid format, used in register and in change_email
TEST_VALID_EMAIL = "test_valid@example.com"
TEST_EMAILS = [TEST_EMAIL, TEST_OTHER_EMAIL, TEST_NEW_EMAIL, TEST_VALID_EMAIL]

# test course
TEST_COURSE_NAME = "test_course"
TEST_ABSENCE_LIMIT = 10
TEST_DEFAULT_PRESENCE = True
TEST_START_DATE = date(2026, 2, 1)
TEST_END_DATE = date(2026, 6, 30)
TEST_SCHEDULE = {0: 2, 2: 1, 4: 3}  # Monday: 2 classes, Wednesday: 1, Friday: 3

# test holiday
TEST_HOLIDAY_START = date(2026, 4, 20)
TEST_HOLIDAY_END = date(2026, 4, 22)
TEST_HOLIDAY_DESC = "test_holiday"



# cleans up leftovers of test users in the database
def cleanup():
    # for each test email
    for email in TEST_EMAILS:
        user = get_user(email)
        # if a user with the email is found, removes it from the database
        if user is not None:
            delete_user(user[0])  # user[0] is the user's id



# creates the test user before each test and removes it afterwards, so the tests don't depend on the order
@pytest.fixture
def user_id():
    cleanup()  # cleans up before creating the test user
    userid = create_user(TEST_NAME, TEST_EMAIL, TEST_HASH) 
    yield userid  # delivers the id to the test
    cleanup()  # after the test finishes, cleans up again

# The test doesn't need to worry about creating and removing the user, it just receives the id through yield.

# creates a course for the test user
# removed together with the user by ON DELETE CASCADE
@pytest.fixture
def course_id(user_id):
    return create_course(user_id, TEST_COURSE_NAME, TEST_ABSENCE_LIMIT, TEST_DEFAULT_PRESENCE, TEST_START_DATE, TEST_END_DATE, TEST_SCHEDULE)

# creates a holiday for the test user
# removed together with the user by ON DELETE CASCADE
@pytest.fixture
def holiday_id(user_id):
    return add_holiday(TEST_HOLIDAY_START, TEST_HOLIDAY_END, TEST_HOLIDAY_DESC, user_id)



# client simulates a browser making requests to the real app from main.py
@pytest.fixture
def client():
    flask_app.config["TESTING"] = True  # shows the errors
    flask_app.config["WTF_CSRF_ENABLED"] = False  # turns off CSRF so the tests don't fail

    yield flask_app.test_client()  # delivers the client to the test

    # restores the default configuration
    flask_app.config["TESTING"] = False
    flask_app.config["WTF_CSRF_ENABLED"] = True



# simulates a logged-in user by putting the data directly into the client's session
def login(client, user_id, name=TEST_NAME):
    with client.session_transaction() as sess:
        sess["user_id"] = user_id  # used by login_required and by the routes
        sess["user"] = name  # used by the home and by the sidebar
