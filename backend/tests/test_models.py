import pytest
from datetime import date
from app.attendance import Course

from app.models import user_exists, email_exists, create_user, get_user, get_user_hash, update_user_hash, delete_user, create_course, get_course, get_courses, get_schedule, get_user_info, update_user_name, update_user_email, update_course, delete_course, update_schedule, set_attendance, get_attendances, delete_attendance, add_holiday, get_holidays, delete_holiday, holiday_overlaps, build_course
from conftest import TEST_NAME, TEST_EMAIL, TEST_HASH, TEST_OTHER_NAME, TEST_OTHER_EMAIL, TEST_NEW_EMAIL, TEST_COURSE_NAME, TEST_ABSENCE_LIMIT, TEST_DEFAULT_PRESENCE, TEST_START_DATE, TEST_END_DATE, TEST_SCHEDULE, TEST_HOLIDAY_START, TEST_HOLIDAY_END, TEST_HOLIDAY_DESC

# the user, course and holiday constants come from conftest.py, the same ones the fixtures use
# this way the database cleanup (cleanup) always removes the emails that the tests create

# class day used in the attendance tests (Monday within the course period)
TEST_DAY = date(2026, 3, 2)

# AI usage: learn how to correctly implement the unit tests for the functions of the models module, ensuring that all features are tested correctly and that the expected results are validated. tips to improve the organization of the tests.
# AI usage: while searching for the source of a test failure, it was recommended to keep the variables' information at the beginning of the code so it can be accessed by all the tests, making it easy to change the values and not linking the tests together. Later, with conftest.py, this data moved there, shared by all the test files.

# the user_id, course_id and holiday_id fixtures (and the database cleanup) are in conftest.py, shared with the other test files

# here there is only the working case of each function and the most important rules
# "another person's user" cases for courses and holidays are already tested in the routes (test_routes.py and test_holidays.py)

# creates a second user; depends on user_id to use the same cleanup
@pytest.fixture
def other_user_id(user_id):
    return create_user(TEST_OTHER_NAME, TEST_OTHER_EMAIL, TEST_HASH)

# create_user must return the id and then user_exists and email_exists must return True
def test_create_user(user_id):
    assert isinstance(user_id, int)
    assert user_exists(TEST_NAME) == True
    assert email_exists(TEST_EMAIL) == True

# create_user with a repeated email must return None
def test_create_user_duplicate_email(user_id):
    assert create_user("other_user", TEST_EMAIL, "other_hash") is None

# get_user must return (id, name, hash) searching by email
def test_get_user(user_id):
    assert get_user(TEST_EMAIL) == (user_id, TEST_NAME, TEST_HASH)

# update_user_hash must update the user's hash and return True
def test_update_user_hash(user_id):
    assert update_user_hash(user_id, "new_hash") == True
    assert get_user_hash(user_id) == "new_hash"

# update_user_name must change the name and keep the email
def test_update_user_name(user_id):
    assert update_user_name(user_id, "new_name") == True
    assert get_user_info(user_id) == ("new_name", TEST_EMAIL)

# update_user_email must change the email, and the old email no longer exists
def test_update_user_email(user_id):
    assert update_user_email(user_id, TEST_NEW_EMAIL) == True
    assert get_user_info(user_id) == (TEST_NAME, TEST_NEW_EMAIL)
    assert email_exists(TEST_EMAIL) == False

# update_user_email with another account's email must return None and change nothing
def test_update_user_email_duplicate(user_id, other_user_id):
    assert update_user_email(other_user_id, TEST_EMAIL) is None
    assert get_user_info(other_user_id) == (TEST_OTHER_NAME, TEST_OTHER_EMAIL)

# delete_user must remove the user and return True, then user_exists and email_exists must return False
def test_delete_user(user_id):
    assert delete_user(user_id) == True
    assert user_exists(TEST_NAME) == False
    assert email_exists(TEST_EMAIL) == False

# get_course must return (id, name, absence limit, default presence, start, end)
def test_get_course(user_id, course_id):
    assert get_course(course_id, user_id) == (course_id, TEST_COURSE_NAME, TEST_ABSENCE_LIMIT, TEST_DEFAULT_PRESENCE, TEST_START_DATE, TEST_END_DATE)

# get_courses must return the user's courses ordered by name
def test_get_courses(user_id, course_id):
    other_id = create_course(user_id, "a_course", 5, False, TEST_START_DATE, TEST_END_DATE, {1: 1})
    courses = get_courses(user_id)
    assert [c[0] for c in courses] == [other_id, course_id]
    assert courses[1] == (course_id, TEST_COURSE_NAME, TEST_ABSENCE_LIMIT, TEST_DEFAULT_PRESENCE, TEST_START_DATE, TEST_END_DATE)


# update_course must change the course data and return True
def test_update_course(user_id, course_id):
    assert update_course(course_id, user_id, "new_course", 3, False, TEST_START_DATE, TEST_END_DATE) == True
    assert get_course(course_id, user_id) == (course_id, "new_course", 3, False, TEST_START_DATE, TEST_END_DATE)

# delete_course must remove the course and its schedule (ON DELETE CASCADE)
def test_delete_course(user_id, course_id):
    assert delete_course(course_id, user_id) == True
    assert get_course(course_id, user_id) is None
    assert get_schedule(course_id) == {}

# update_schedule must replace the old schedule with the new one
def test_update_schedule(course_id):
    new_schedule = {1: 2, 3: 1} # Tuesday: 2 classes, Thursday: 1 class
    assert update_schedule(course_id, new_schedule) == True
    assert get_schedule(course_id) == new_schedule


# set_attendance must save the day's attendance and return the id
def test_set_attendance(course_id):
    attendance_id = set_attendance(course_id, TEST_DAY, 2, 1)
    assert isinstance(attendance_id, int)
    assert get_attendances(course_id) == {TEST_DAY: (2, 1)}

# set_attendance on the same day must update the existing record instead of creating another one
def test_set_attendance_update(course_id):
    first_id = set_attendance(course_id, TEST_DAY, 2, 1)
    second_id = set_attendance(course_id, TEST_DAY, 2, 0)
    assert first_id == second_id
    assert get_attendances(course_id) == {TEST_DAY: (2, 0)}

# delete_attendance must remove the day's attendance and return True
def test_delete_attendance(course_id):
    set_attendance(course_id, TEST_DAY, 2, 1)
    assert delete_attendance(course_id, TEST_DAY) == True
    assert get_attendances(course_id) == {}


# get_holidays must return (id, start, end, description) ordered by start date
def test_get_holidays(user_id, holiday_id):
    # holiday that starts before the fixture's holiday, so it must come first in the list
    first_day = date(2026, 3, 1)
    first_id = add_holiday(first_day, first_day, "a_holiday", user_id)
    holidays = get_holidays(user_id)
    assert holidays == [
        (first_id, first_day, first_day, "a_holiday"),
        (holiday_id, TEST_HOLIDAY_START, TEST_HOLIDAY_END, TEST_HOLIDAY_DESC),
    ]

# delete_holiday must remove the holiday and return True
def test_delete_holiday(user_id, holiday_id):
    assert delete_holiday(user_id, holiday_id) == True
    assert get_holidays(user_id) == []

# holiday_overlaps must return True when the range falls inside a holiday
def test_holiday_overlaps(user_id, holiday_id):
    assert holiday_overlaps(user_id, date(2026, 4, 21), date(2026, 4, 21)) == True

# holiday_overlaps must return True when the range touches the last day of the holiday
def test_holiday_overlaps_same_day(user_id, holiday_id):
    assert holiday_overlaps(user_id, TEST_HOLIDAY_END, date(2026, 4, 25)) == True

# holiday_overlaps must return False when the range starts after the holiday
def test_holiday_overlaps_no_overlap(user_id, holiday_id):
    assert holiday_overlaps(user_id, date(2026, 4, 23), date(2026, 4, 30)) == False


# build_course must build the Course object with the data from the database
def test_build_course(user_id, course_id, holiday_id):
    set_attendance(course_id, TEST_DAY, 2, 1)

    # fetches from the database the data that build_course receives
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
    # the holidays come without the holiday_id: (start, end, description)
    assert course.holidays == [(TEST_HOLIDAY_START, TEST_HOLIDAY_END, TEST_HOLIDAY_DESC)]
