from app.attendance import Course, holiday_desc, day_info, course_stats, holiday_classes, parse_month, shift_month, format_month, month_grid
from datetime import date

# How to run tests:
# cd backend
# python -m pytest tests/test_attendance.py -v

# Calendar reference (Aug 2026): Mon 3, Tue 4, Wed 5, Thu 6, Mon 10, Wed 12, Mon 17, Wed 19

# uso de ia : aprender a implementar corretamente os testes unitários para as funções do módulo attendance, garantindo que todas as funcionalidades sejam testadas corretamente e que os resultados esperados sejam validados. dicas para melhorar a organização dos testes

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

def test_holiday_desc():
    c = create_course()
    c.holidays = [
        (date(2026, 9, 1), date(2026, 9, 3), "Feriado"),
        (date(2026, 10, 10), date(2026, 10, 12), "Outro Feriado"),
    ]
    assert holiday_desc(c, date(2026, 9, 1)) == "Feriado"
    assert holiday_desc(c, date(2026, 9, 3)) == "Feriado"
    assert holiday_desc(c, date(2026, 10, 11)) == "Outro Feriado"
    assert holiday_desc(c, date(2026, 9, 4)) is None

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
    c = create_course()  # aulas segunda (2) e quarta (2), de 01/08 a 15/12
    c.holidays = [
        (date(2026, 7, 20), date(2026, 8, 4), "Recesso"),     # começa antes do curso: só conta seg 03/08
        (date(2026, 9, 1), date(2026, 9, 1), "Terça"),        # terça não tem aula
        (date(2026, 10, 12), date(2026, 10, 14), "Semana"),   # seg 12 e qua 14
        (date(2026, 12, 20), date(2026, 12, 31), "Natal"),    # depois do curso
    ]
    assert holiday_classes(c) == [
        {"day": date(2026, 8, 3), "desc": "Recesso", "classes": 2},
        {"day": date(2026, 10, 12), "desc": "Semana", "classes": 2},
        {"day": date(2026, 10, 14), "desc": "Semana", "classes": 2},
    ]

def test_holiday_classes_none():
    c = create_course()
    assert holiday_classes(c) == []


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

def test_format_month():
    assert format_month(2026, 9) == "2026-09"
    assert format_month(2026, 12) == "2026-12"

def test_month_grid():
    c = create_course()
    today = date(2026, 9, 15)
    weeks = month_grid(c, 2026, 9, today)

    assert len(weeks) == 5                              # Set/2026 ocupa 5 semanas
    assert all(len(w) == 7 for w in weeks)
    assert weeks[0][0]["date"] == date(2026, 8, 30)     # começa num domingo de agosto
    assert weeks[0][0]["in_month"] is False

    # 09/09/2026 é quarta, dia de aula, já passou -> clicável
    wed = weeks[1][3]
    assert wed["date"] == date(2026, 9, 9)
    assert wed["clickable"] is True

    # 10/09 é quinta, sem aula -> não clicável
    assert weeks[1][4]["clickable"] is False

    # 30/09 é quarta, futuro -> clicável (pra poder marcar "No class" antes)
    assert weeks[4][3]["clickable"] is True

    # 01/10 é dia do mês seguinte -> fica apagado e não clicável
    assert weeks[4][4]["in_month"] is False
    assert weeks[4][4]["clickable"] is False