import pytest
from flask import get_flashed_messages
from app.models import add_holiday, get_holidays, create_user
from conftest import login, TEST_HASH, TEST_OTHER_NAME, TEST_OTHER_EMAIL, TEST_HOLIDAY_START, TEST_HOLIDAY_END, TEST_HOLIDAY_DESC

# tests for the holidays.py routes
# the user_id, holiday_id and client fixtures (and the database cleanup) are in conftest.py
# the holiday and second user constants also come from conftest.py

# AI usage: helped choose which cases to test in the routes (invalid dates, overlap, wrong user)


# creates a second user with a holiday of their own
@pytest.fixture
def other_holiday_id(user_id):
    other_id = create_user(TEST_OTHER_NAME, TEST_OTHER_EMAIL, TEST_HASH)
    return add_holiday(TEST_HOLIDAY_START, TEST_HOLIDAY_END, "other_holiday", other_id)

# builds the registration form; the tests only change the field that matters
# the dates go as text "YYYY-MM-DD", just like the browser's input type="date" sends
def holiday_form(description=TEST_HOLIDAY_DESC, start=TEST_HOLIDAY_START.isoformat(), end=TEST_HOLIDAY_END.isoformat()):
    return {"description": description, "start_date": start, "end_date": end}



# with login the page must open and show the user's holiday description
def test_list_holidays(client, user_id, holiday_id):
    login(client, user_id)
    response = client.get("/holidays/")
    assert response.status_code == 200
    assert TEST_HOLIDAY_DESC.encode() in response.data 
    # response.data is bytes, that's why the encode()

# the page must not show another user's holidays
def test_list_holidays_other_user(client, user_id, other_holiday_id):
    login(client, user_id)
    response = client.get("/holidays/")
    assert b"other_holiday" not in response.data



# with valid data it must save to the database, notify with "success" and go back to the list
def test_create_holiday(client, user_id):
    login(client, user_id)
    with client:
        response = client.post("/holidays/", data=holiday_form())
        assert response.status_code == 302
        assert response.headers["Location"].endswith("/holidays/")
        assert get_flashed_messages(with_categories=True) == [("success", "Holiday added")]

    # checks whether the holiday was saved to the database correctly
    holidays = get_holidays(user_id)
    assert len(holidays) == 1
    assert holidays[0][1:] == (TEST_HOLIDAY_START, TEST_HOLIDAY_END, TEST_HOLIDAY_DESC) 
    # [1:] skips the holiday_id

# without an end date the holiday must be a single day (end = start)
def test_create_holiday_one_day(client, user_id):
    login(client, user_id)
    client.post("/holidays/", data=holiday_form(end=""))
    holidays = get_holidays(user_id)
    assert holidays[0][1] == TEST_HOLIDAY_START
    assert holidays[0][2] == TEST_HOLIDAY_START

# without a description it must give a 400 error and save nothing
def test_create_holiday_empty_description(client, user_id):
    login(client, user_id)
    with client:
        response = client.post("/holidays/", data=holiday_form(description="   ")) # only spaces counts as empty
        assert response.status_code == 400
        assert get_flashed_messages(with_categories=True) == [("error", "Please enter a description")]
    assert get_holidays(user_id) == []

# start date in the wrong format must give a 400 error and save nothing
def test_create_holiday_invalid_date(client, user_id):
    login(client, user_id)
    with client:
        response = client.post("/holidays/", data=holiday_form(start="not_a_date"))
        assert response.status_code == 400
        assert get_flashed_messages(with_categories=True) == [("error", "Please fill in all fields with valid values")]
    assert get_holidays(user_id) == []

# end date before the start date must give a 400 error and save nothing
def test_create_holiday_end_before_start(client, user_id):
    login(client, user_id)
    with client:
        # swaps the dates on purpose
        response = client.post("/holidays/", data=holiday_form(start=TEST_HOLIDAY_END.isoformat(), end=TEST_HOLIDAY_START.isoformat()))
        assert response.status_code == 400
        assert get_flashed_messages(with_categories=True) == [("error", "End date must be after start date")]
    assert get_holidays(user_id) == []

# a holiday on top of another one that already exists must give a 400 error and keep only the first one
def test_create_holiday_overlap(client, user_id, holiday_id):
    login(client, user_id)
    with client:
        # Apr 21 falls inside the fixture's holiday (Apr 20 to Apr 22)
        response = client.post("/holidays/", data=holiday_form(description="overlap", start="2026-04-21", end="2026-04-25"))
        assert response.status_code == 400
        assert get_flashed_messages(with_categories=True) == [("error", "There is already a holiday on one of these days")]
    assert len(get_holidays(user_id)) == 1



# must delete the holiday, notify with "success" and go back to the list
def test_remove_holiday(client, user_id, holiday_id):
    login(client, user_id)
    with client:
        response = client.post(f"/holidays/{holiday_id}/delete")
        assert response.status_code == 302
        assert response.headers["Location"].endswith("/holidays/")
        assert get_flashed_messages(with_categories=True) == [("success", "Holiday removed")]
    assert get_holidays(user_id) == []

# a user cannot delete another user's holiday; it must respond as if it didn't exist
def test_remove_holiday_other_user(client, user_id, other_holiday_id):
    login(client, user_id)
    with client:
        client.post(f"/holidays/{other_holiday_id}/delete")
        assert get_flashed_messages(with_categories=True) == [("error", "Holiday not found")]
