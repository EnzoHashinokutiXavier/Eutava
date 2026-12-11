import pytest
from datetime import date
from flask import get_flashed_messages
from app.models import create_user, get_user, create_course, get_courses, get_course, get_schedule, get_attendances, set_attendance
from conftest import login, TEST_HASH, TEST_OTHER_NAME, TEST_OTHER_EMAIL, TEST_COURSE_NAME, TEST_ABSENCE_LIMIT, TEST_DEFAULT_PRESENCE, TEST_START_DATE, TEST_END_DATE, TEST_SCHEDULE

# AI usage: helped choose which cases to test in the routes (invalid fields, calendar month, wrong user) and understand how to correctly implement the tests


# second user's course, used to test that a user doesn't touch another user's course
TEST_OTHER_COURSE = "other_course"

# day within the course period
TEST_DAY = date(2026, 2, 2)


# creates a second user with a course of their own
# removed in the conftest cleanup
@pytest.fixture
def other_course_id(user_id):
    other_id = create_user(TEST_OTHER_NAME, TEST_OTHER_EMAIL, TEST_HASH)
    return create_course(other_id, TEST_OTHER_COURSE, TEST_ABSENCE_LIMIT, TEST_DEFAULT_PRESENCE, TEST_START_DATE, TEST_END_DATE, TEST_SCHEDULE)

# fetches the second user's courses directly from the database
# used to check that they were not changed/deleted by another user
def get_courses_of_other():
    other_user = get_user(TEST_OTHER_EMAIL)  
    other_id = other_user[0]
    return get_courses(other_id)

# builds the course form; the tests only change the field that matters
def course_form(name=TEST_COURSE_NAME, absence_limit=str(TEST_ABSENCE_LIMIT), start=TEST_START_DATE.isoformat(), end=TEST_END_DATE.isoformat(), default_presence="on", classes=None):

    # classes is a dict equal to the form fields 0 to 6
    # the numbers go as text because the browser form always sends text
    if classes is None:
        classes = {0: "2", 2: "1", 4: "3"}

    # AI usage: suggested passing None for classes in the parameter and creating the dict inside the function, to avoid the dict being shared between the tests and causing side effects

    # fields that always go in the form
    form = {
        "name": name,
        "absence_limit": absence_limit,
        "start_date": start,
        "end_date": end,
    }

    # default_presence "on" is what the checkbox sends when it is checked
    # an unchecked checkbox sends nothing, that's why it is only added when it has a value
    if default_presence:
        form["default_presence"] = default_presence

    # each day with classes becomes a field: classes_0 = Monday, classes_1 = Tuesday ...
    for day, count in classes.items():
        form[f"classes_{day}"] = count

    return form

# builds the attendance form
# action is the clicked button ("clear" or "noclass") and m is the calendar month
# both are None by default because not every form sends them
def attendance_form(day=TEST_DAY.isoformat(), qtd_classes="2", absences="0", action=None, m=None):
    form = {
        "date": day,
        "qtd_classes": qtd_classes,
        "absences": absences,
    }
    if action:
        form["action"] = action
    if m:
        form["m"] = m  # only the calendar sends the month
    return form



# with login the page must open and show the name of the user's course
def test_list_courses(client, user_id, course_id):
    login(client, user_id)
    response = client.get("/courses/")
    assert response.status_code == 200  # 200 = page opened normally
    assert TEST_COURSE_NAME.encode() in response.data
    # response.data is bytes, that's why the encode()

# the page must not show another user's courses
def test_list_courses_other_user(client, user_id, other_course_id):
    login(client, user_id)
    response = client.get("/courses/")
    assert TEST_OTHER_COURSE.encode() not in response.data



# GET must open the new course form
def test_new_course_form(client, user_id):
    login(client, user_id)
    response = client.get("/courses/new")
    assert response.status_code == 200

# with valid data it must save to the database, notify with "success" and go back to the list
def test_new_course(client, user_id):
    login(client, user_id)

    # "with client" allows reading the flash messages right after the request
    with client:
        response = client.post("/courses/new", data=course_form())
        assert response.status_code == 302  # 302 = redirected
        assert response.headers["Location"].endswith("/courses/")
        assert get_flashed_messages(with_categories=True) == [("success", "Course created")]

    # checks whether the course was saved to the database
    courses = get_courses(user_id)
    assert len(courses) == 1  # only one course was created

    # splits each column of the tuple into a variable to check them one by one
    new_course_id, name, absence_limit, default_presence, start_date, end_date = courses[0]
    assert name == TEST_COURSE_NAME
    assert absence_limit == TEST_ABSENCE_LIMIT
    assert default_presence is True  # the checkbox was checked
    assert start_date == TEST_START_DATE
    assert end_date == TEST_END_DATE

    # checks the weekdays with classes
    assert get_schedule(new_course_id) == TEST_SCHEDULE

# absence limit that is not a number must give a 400 error and save nothing
def test_new_course_invalid_values(client, user_id):
    login(client, user_id)
    form = course_form(absence_limit="abc")

    with client:
        response = client.post("/courses/new", data=form)
        assert response.status_code == 400  # 400 = form with a problem
        assert get_flashed_messages(with_categories=True) == [("error", "Please fill in all fields with valid values")]

    assert get_courses(user_id) == []  # no course was saved

# number of classes has to be a positive number
def test_new_course_invalid_classes(client, user_id):
    login(client, user_id)
    form = course_form(classes={0: "0"})  # Monday with 0 classes

    with client:
        response = client.post("/courses/new", data=form)
        assert response.status_code == 400
        assert get_flashed_messages(with_categories=True) == [("error", "Number of classes must be a positive number")]

    assert get_courses(user_id) == []

# without a name it must give a 400 error and save nothing
def test_new_course_empty_name(client, user_id):
    login(client, user_id)
    form = course_form(name="   ")  # only spaces counts as empty

    with client:
        response = client.post("/courses/new", data=form)
        assert response.status_code == 400
        assert get_flashed_messages(with_categories=True) == [("error", "Please enter the course name")]

    assert get_courses(user_id) == []

# negative absence limit must give a 400 error and save nothing
def test_new_course_negative_absence_limit(client, user_id):
    login(client, user_id)
    form = course_form(absence_limit="-1")

    with client:
        response = client.post("/courses/new", data=form)
        assert response.status_code == 400
        assert get_flashed_messages(with_categories=True) == [("error", "Absence limit can't be negative")]

    assert get_courses(user_id) == []

# end date before the start date must give a 400 error and save nothing
def test_new_course_end_before_start(client, user_id):
    login(client, user_id)

    # swaps the dates on purpose: starts in June and ends in February
    wrong_start = TEST_END_DATE.isoformat()
    wrong_end = TEST_START_DATE.isoformat()
    form = course_form(start=wrong_start, end=wrong_end)

    with client:
        response = client.post("/courses/new", data=form)
        assert response.status_code == 400
        assert get_flashed_messages(with_categories=True) == [("error", "End date must be after start date")]

    assert get_courses(user_id) == []

# without any day with classes it must give a 400 error and save nothing
def test_new_course_no_schedule(client, user_id):
    login(client, user_id)
    form = course_form(classes={})  # no day selected

    with client:
        response = client.post("/courses/new", data=form)
        assert response.status_code == 400
        assert get_flashed_messages(with_categories=True) == [("error", "Select at least one weekday with classes")]

    assert get_courses(user_id) == []



# with login the course page must open and show its name
def test_course_detail(client, user_id, course_id):
    login(client, user_id)
    response = client.get(f"/courses/{course_id}")
    assert response.status_code == 200
    assert TEST_COURSE_NAME.encode() in response.data

# the ?m= in the URL chooses the calendar month
def test_course_detail_month(client, user_id, course_id):
    login(client, user_id)
    response = client.get(f"/courses/{course_id}?m=2026-03")
    assert b"March 2026" in response.data  # calendar title

# a user cannot see another user's course; it must notify with "error" and go back to the list
def test_course_detail_other_user(client, user_id, other_course_id):
    login(client, user_id)
    with client:
        response = client.get(f"/courses/{other_course_id}")
        assert response.status_code == 302
        assert response.headers["Location"].endswith("/courses/")
        assert get_flashed_messages(with_categories=True) == [("error", "Course not found")]



# GET must open the form already filled in with the course name
def test_edit_course_form(client, user_id, course_id):
    login(client, user_id)
    response = client.get(f"/courses/{course_id}/edit")
    assert response.status_code == 200

    # the name field must come filled in in the html: <input ... value="test_course">
    expected = f'value="{TEST_COURSE_NAME}"'
    assert expected.encode() in response.data

# with valid data it must update the database, notify with "success" and go to the course page
def test_edit_course(client, user_id, course_id):
    login(client, user_id)

    # new data: another name, limit 5, checkbox unchecked, classes only on Tuesday and Thursday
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

    # checks whether it changed in the database
    course = get_course(course_id, user_id)
    assert course[1] == "new_name"   # name
    assert course[2] == 5            # absence limit
    assert course[3] is False        # default presence

    # the old schedule (Mon, Wed, Fri) was replaced by the new one, not added to it
    assert get_schedule(course_id) == {1: 2, 3: 2}

# invalid values must give a 400 error and change nothing
def test_edit_course_invalid_values(client, user_id, course_id):
    login(client, user_id)
    form = course_form(name="new_name", absence_limit="abc")

    with client:
        response = client.post(f"/courses/{course_id}/edit", data=form)
        assert response.status_code == 400
        assert get_flashed_messages(with_categories=True) == [("error", "Please fill in all fields with valid values")]

    # the name is still the old one
    course = get_course(course_id, user_id)
    assert course[1] == TEST_COURSE_NAME

# without a name it must go back to the edit form with "error" and change nothing
# unlike new_course, here the validation errors redirect instead of returning 400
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

# a user cannot edit another user's course; it must respond as if it didn't exist
def test_edit_course_other_user(client, user_id, other_course_id):
    login(client, user_id)
    form = course_form(name="hacked")  # tries to change the name of the other user's course

    with client:
        client.post(f"/courses/{other_course_id}/edit", data=form)
        assert get_flashed_messages(with_categories=True) == [("error", "Course not found")]

    # checks that the name of the other user's course didn't change
    other_course = get_courses_of_other()[0]
    assert other_course[1] == TEST_OTHER_COURSE



# must delete the course, notify with "success" and go back to the list
def test_remove_course(client, user_id, course_id):
    login(client, user_id)
    with client:
        response = client.post(f"/courses/{course_id}/delete")
        assert response.status_code == 302
        assert response.headers["Location"].endswith("/courses/")
        assert get_flashed_messages(with_categories=True) == [("success", "Course deleted")]

    assert get_course(course_id, user_id) is None  # it no longer exists

# a user cannot delete another user's course; it must respond as if it didn't exist
def test_remove_course_other_user(client, user_id, other_course_id):
    login(client, user_id)
    with client:
        client.post(f"/courses/{other_course_id}/delete")
        assert get_flashed_messages(with_categories=True) == [("error", "Course not found")]

    # the other user's course is still there
    other_courses = get_courses_of_other()
    assert len(other_courses) == 1



# get_attendances returns a dict {day: (classes, absences)}

# with valid data it must save the attendance, notify with "success" and go back to the home
def test_mark_attendance(client, user_id, course_id):
    login(client, user_id)
    url = f"/courses/{course_id}/attendance"
    form = attendance_form(qtd_classes="2", absences="1")  # 2 classes, 1 absence

    with client:
        response = client.post(url, data=form)
        assert response.status_code == 302
        assert response.headers["Location"] == "/"  # without the "m" field it goes back to the home
        assert get_flashed_messages(with_categories=True) == [("success", "Attendance saved")]

    assert get_attendances(course_id) == {TEST_DAY: (2, 1)}

# coming from the calendar (with the "m" field) it must go back to the course page in the same month
def test_mark_attendance_back_to_calendar(client, user_id, course_id):
    login(client, user_id)
    url = f"/courses/{course_id}/attendance"
    form = attendance_form(m="2026-02")

    response = client.post(url, data=form)
    assert response.headers["Location"].endswith(f"/courses/{course_id}?m=2026-02")

# "No class" button must save 0 classes and 0 absences, even if the form sends other numbers
def test_mark_attendance_no_class(client, user_id, course_id):
    login(client, user_id)
    url = f"/courses/{course_id}/attendance"
    form = attendance_form(qtd_classes="2", absences="2", action="noclass")

    client.post(url, data=form)
    assert get_attendances(course_id) == {TEST_DAY: (0, 0)}

# "clear" button must delete the day's record
def test_mark_attendance_clear(client, user_id, course_id):
    set_attendance(course_id, TEST_DAY, 2, 1)  # saves an attendance to clear it afterwards
    login(client, user_id)
    url = f"/courses/{course_id}/attendance"

    with client:
        client.post(url, data=attendance_form(action="clear"))
        assert get_flashed_messages(with_categories=True) == [("success", "Attendance cleared for this day")]

    assert get_attendances(course_id) == {}

# date in the wrong format must notify with "error" and save nothing
def test_mark_attendance_invalid_date(client, user_id, course_id):
    login(client, user_id)
    url = f"/courses/{course_id}/attendance"

    with client:
        client.post(url, data=attendance_form(day="not_a_date"))
        assert get_flashed_messages(with_categories=True) == [("error", "Please fill in all fields with valid values")]

    assert get_attendances(course_id) == {}

# day outside the course period must notify with "error" and save nothing
def test_mark_attendance_outside_period(client, user_id, course_id):
    login(client, user_id)
    url = f"/courses/{course_id}/attendance"

    with client:
        client.post(url, data=attendance_form(day="2026-07-01"))  # one day after the end of the course
        assert get_flashed_messages(with_categories=True) == [("error", "Date is outside the course period")]

    assert get_attendances(course_id) == {}

# more absences than classes must notify with "error" and save nothing
def test_mark_attendance_too_many_absences(client, user_id, course_id):
    login(client, user_id)
    url = f"/courses/{course_id}/attendance"
    form = attendance_form(qtd_classes="2", absences="3")  # 3 absences in 2 classes

    with client:
        client.post(url, data=form)
        assert get_flashed_messages(with_categories=True) == [("error", "Number of absences must be between 0 and number of classes")]

    assert get_attendances(course_id) == {}

# a user cannot mark attendance in another user's course
def test_mark_attendance_other_user(client, user_id, other_course_id):
    login(client, user_id)
    url = f"/courses/{other_course_id}/attendance"

    with client:
        client.post(url, data=attendance_form())
        assert get_flashed_messages(with_categories=True) == [("error", "Course not found")]

    assert get_attendances(other_course_id) == {}
