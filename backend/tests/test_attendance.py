from app.attendance import Course, day_info, course_stats, holiday_classes, parse_month, shift_month, month_grid
from datetime import date

# How to run tests:
# cd backend
# python -m pytest tests/test_attendance.py -v

# Calendar reference (Aug 2026): Mon 3, Tue 4, Wed 5, Thu 6, Mon 10, Wed 12, Mon 17, Wed 19

# AI usage: learn how to correctly implement the unit tests for the functions of the attendance module, ensuring that all features are tested correctly and that the expected results are validated. tips to improve the organization of the tests

def create_course(default_present=True):
    c = Course(
        name="Cálculo",
        max_abs=10,
        default_present=default_present,
        start_date=date(2026, 8, 1),
        end_date=date(2026, 12, 15),
    )
    c.schedule = {0: 2, 2: 2}  # Monday and Wednesday have 2 classes
    return c

# holiday_desc has no test of its own because test_day_info_holiday already goes through it

def test_day_info_out_of_range():
    c = create_course()
    today = date(2026, 8, 10)

    assert day_info(c, date(2026, 7, 31), today) == {"type": "out"}
    assert day_info(c, date(2026, 12, 16), today) == {"type": "out"}

def test_day_info_no_class():
    c = create_course()
    today = date(2026, 8, 10)

    assert day_info(c, date(2026, 8, 4), today) == {"type": "none"}  # Tuesday
    assert day_info(c, date(2026, 8, 6), today) == {"type": "none"}  # Thursday

def test_day_info_holiday():
    c = create_course()
    c.holidays = [(date(2026, 8, 10), date(2026, 8, 12), "Feriado")]
    today = date(2026, 8, 20)

    assert day_info(c, date(2026, 8, 10), today) == {"type": "holiday", "desc": "Feriado", "schedules": 0, "absences": 0}

def test_day_info_recorded():
    c = create_course()
    c.attendances = {
        date(2026, 8, 3): (2, 0),   # Attended all classes
        date(2026, 8, 5): (2, 1),   # Missed one class
        date(2026, 8, 10): (2, 2),  # Missed all classes
        date(2026, 8, 12): (0, 0),  # Class cancelled
    }
    today = date(2026, 8, 20)

    assert day_info(c, date(2026, 8, 3), today) == {"type": "present", "schedules": 2, "absences": 0}
    assert day_info(c, date(2026, 8, 5), today) == {"type": "partial", "schedules": 2, "absences": 1}
    assert day_info(c, date(2026, 8, 10), today) == {"type": "missed", "schedules": 2, "absences": 2}
    assert day_info(c, date(2026, 8, 12), today) == {"type": "noclass", "schedules": 0, "absences": 0}

def test_day_info_not_recorded():
    c = create_course()
    today = date(2026, 8, 10)

    assert day_info(c, date(2026, 8, 3), today) == {"type": "present", "schedules": 2, "absences": 0, "auto": True}
    assert day_info(c, date(2026, 8, 10), today) == {"type": "pending", "schedules": 2, "absences": 0}
    assert day_info(c, date(2026, 8, 12), today) == {"type": "future", "schedules": 2, "absences": 0}

def test_day_info_not_recorded_default_absent():
    c = create_course(default_present=False)
    today = date(2026, 8, 10)

    assert day_info(c, date(2026, 8, 3), today) == {"type": "missed", "schedules": 2, "absences": 2, "auto": True}

def test_course_stats_safe():
    c = create_course()
    c.attendances = {
        date(2026, 8, 3): (2, 0),
        date(2026, 8, 5): (2, 1),
    }
    today = date(2026, 8, 6)

    assert course_stats(c, today, 50) == {"used": 1, "max": 10, "status": "safe"}

def test_course_stats_warn():
    c = create_course()
    c.attendances = {
        date(2026, 8, 3): (2, 0),
        date(2026, 8, 5): (2, 1),
    }
    today = date(2026, 8, 6)

    # 1 of 10 absences = 10%, which reaches warn_at = 5%
    assert course_stats(c, today, 5) == {"used": 1, "max": 10, "status": "warn"}

def test_course_stats_risk():
    c = create_course(default_present=False)
    today = date(2026, 8, 20)

    # Aug 3, 5, 10, 12, 17, 19 auto-missed: 6 days x 2 classes = 12 absences
    assert course_stats(c, today, 50) == {"used": 12, "max": 10, "status": "risk"}

def test_holiday_classes():
    c = create_course()  # classes Monday (2) and Wednesday (2), from Aug 1 to Dec 15
    c.holidays = [
        (date(2026, 7, 20), date(2026, 8, 4), "Recesso"),     # starts before the course: only counts Mon Aug 3
        (date(2026, 9, 1), date(2026, 9, 1), "Terça"),        # Tuesday has no class
        (date(2026, 10, 12), date(2026, 10, 14), "Semana"),   # Mon 12 and Wed 14
        (date(2026, 12, 20), date(2026, 12, 31), "Natal"),    # after the course
    ]
    assert holiday_classes(c) == [
        {"day": date(2026, 8, 3), "desc": "Recesso", "classes": 2},
        {"day": date(2026, 10, 12), "desc": "Semana", "classes": 2},
        {"day": date(2026, 10, 14), "desc": "Semana", "classes": 2},
    ]


def test_parse_month():
    today = date(2026, 11, 30)
    assert parse_month("2026-09", today) == (2026, 9)
    assert parse_month(None, today) == (2026, 11)
    assert parse_month("", today) == (2026, 11)
    assert parse_month("2026-13", today) == (2026, 11)
    assert parse_month("abc", today) == (2026, 11)
    assert parse_month("0001-01", today) == (2026, 11)
    assert parse_month("9999-12", today) == (2026, 11)

def test_shift_month():
    assert shift_month(2026, 9, 1) == (2026, 10)
    assert shift_month(2026, 12, 1) == (2027, 1)
    assert shift_month(2026, 1, -1) == (2025, 12)

def test_month_grid():
    c = create_course()
    today = date(2026, 9, 15)
    weeks = month_grid(c, 2026, 9, today)

    assert len(weeks) == 5                              # Sep/2026 spans 5 weeks
    for w in weeks: # checks whether each week has 7 days
        assert len(w) == 7
    assert weeks[0][0]["date"] == date(2026, 8, 30)     # starts on a Sunday in August
    assert weeks[0][0]["in_month"] is False

    # Sep 9, 2026 is a Wednesday, a class day, already past -> clickable
    wed = weeks[1][3]
    assert wed["date"] == date(2026, 9, 9)
    assert wed["clickable"] is True

    # Sep 10 is a Thursday, no class -> not clickable
    assert weeks[1][4]["clickable"] is False

    # Sep 30 is a Wednesday, future -> clickable (so that "No class" can be marked in advance)
    assert weeks[4][3]["clickable"] is True

    # Oct 1 is a day of the next month -> appears faded and not clickable
    assert weeks[4][4]["in_month"] is False
    assert weeks[4][4]["clickable"] is False