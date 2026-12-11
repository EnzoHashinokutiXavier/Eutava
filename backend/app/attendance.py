from dataclasses import dataclass, field
from datetime import date, timedelta
import calendar

@dataclass
class Course:
    name: str
    max_abs: int
    default_present: bool
    start_date: date
    end_date: date
    schedule: dict = field(default_factory=dict)
    attendances: dict = field(default_factory=dict)
    holidays: list = field(default_factory=list)
    # AI usage: it was recommended to use default_factory to create empty dictionaries and lists in each instance of the class so they don't share the same dictionary

# returns the holiday description if the day is a holiday, or None if it is not
def holiday_desc(course, day):
    for start, end, desc in course.holidays: # each holiday is a tuple (start, end, desc)
        if start <= day <= end:
            return desc
    return None

# returns information about the day: whether it is a class day, holiday, future, past
def day_info(course, day, today):
    # if the day is outside the course period, returns "out"
    if (day < course.start_date or day > course.end_date):
        return {"type": "out"}

    # if the day is a holiday, returns "holiday" with the holiday description
    schedules_day = course.schedule.get(day.weekday(), 0)
    attendances_day = course.attendances.get(day)
    holiday_description = holiday_desc(course, day)

    if (holiday_description):
        return {"type": "holiday", "desc": holiday_description, "schedules": 0, "absences": 0}

    if not schedules_day and not attendances_day:
        return {"type": "none"}

    # if the day has an attendance/absence record, returns the day type based on the records
    if (attendances_day):
        classes, absences = attendances_day
        if (classes == 0):
            return {"type": "noclass", "schedules": 0, "absences": 0}

        if (absences == 0):
            t = "present"
        elif (absences >= classes):
            t = "missed"
        else:
            t = "partial"
        return {"type": t, "schedules": classes, "absences": absences}

    # if the day has no record but is a class day, returns pending if it is today, future if it is after today, and present or missed if it is before today depending on the course's default_present
    if day > today:
        return {"type": "future", "schedules": schedules_day, "absences": 0}
    
    if day == today:
        return {"type": "pending", "schedules": schedules_day, "absences": 0}

    if (course.default_present):
        return {"type": "present", "schedules": schedules_day, "absences": 0, "auto": True}
    
    return {"type": "missed", "schedules": schedules_day, "absences": schedules_day, "auto": True}

# returns course statistics: how many absences were used, what the absence limit is, and whether it is at risk, warning or safe
def course_stats(course, today, warn_at):
    used = 0
    day = course.start_date # day receives the first day of the course

    # goes through all days of the course and counts how many absences were used, ignoring holidays and days without classes
    while day <= course.end_date:
        info = day_info(course, day, today)
        if info["type"] in ["present", "partial", "missed"]:
            used += info["absences"]
        day += timedelta(days=1)
    
    if used >= course.max_abs:
        return {"used": used, "max": course.max_abs, "status": "risk"}
    elif used / course.max_abs * 100 >= warn_at:
        return {"used": used, "max": course.max_abs, "status": "warn"}
    else:
        return {"used": used, "max": course.max_abs, "status": "safe"}


# course class days that fall on a holiday (cancelled classes)
# returns a list of {"day", "desc", "classes"} in date order
def holiday_classes(course):
    result = []
    day = course.start_date

    while day <= course.end_date:
        classes = course.schedule.get(day.weekday(), 0)
        if classes:
            desc = holiday_desc(course, day)
            if desc:
                result.append({"day": day, "desc": desc, "classes": classes})
        day += timedelta(days=1)

    return result

# converts the text that comes from the URL e.g.: (?m=2026-09) into year and month: (2026, 9)
# if the text comes empty or wrong, uses the current month
def parse_month(value, today):

    # if nothing came in the URL (?m= does not exist), uses the current month
    if not value:
        return today.year, today.month

    try:
        # splits the text by "-"  e.g.: ["2026", "09"]
        parts = value.split("-")

        # converts each part to a number  e.g.: "2026" becomes 2026, "09" becomes 9
        year = int(parts[0])
        month = int(parts[1])

        # creates a date to test whether year and month are valid
        # if it fails, raises ValueError
        date(year, month, 1)
        # AI usage: recommendation to create a date for validation

        # very distant years broke the calendar in tests
        if year < 1900 or year > 2100:
            return today.year, today.month

        return year, month

    # ValueError: text that is not a number or invalid month
    # IndexError: text without "-"
    except (ValueError, IndexError):
        return today.year, today.month

# inverse of parse_month e.g.: (2026, 9) becomes "2026-09"
# used to build the ?m= links of the arrows
def format_month(year, month):

    # :02d pads single-digit numbers with a leading 0
    return f"{year}-{month:02d}"
    
# delta moves one month back or forward (-1 or + 1)
# to use in the calendar's ‹ › arrows
def shift_month(year, month, delta):

    # adds the delta to the month
    month = month + delta

    # if it went past December, it becomes January of the next year
    if month == 13:
        month = 1
        year = year + 1

    # if it went before January, it becomes December of the previous year
    elif month == 0:
        month = 12
        year = year - 1

    return year, month

# builds the calendar of a month, ready for the template to just draw
# returns a list of weeks, and each week is a list of 7 days
def month_grid(course, year, month, today):

    # firstweekday -> 0 = Monday 6 = Sunday
    cal = calendar.Calendar(firstweekday=6)

    # monthdatescalendar returns the weeks of the month, each one with 7 days
    # it includes days from the previous or next month to complete the first and the last week
    month_weeks = cal.monthdatescalendar(year, month)

    weeks = []  # list of weeks

    # for each week
    for week in month_weeks:
        # days of the week
        days = []  
        # for each day of the week
        for day in week:
            # day_info tells the day type: present, missed, future, holiday
            info = day_info(course, day, today)

            # True if the day belongs to the month being shown, False if it is a day "borrowed" from the previous or next month
            in_month = (day.month == month)

            # the day can only be clicked if it belongs to the month shown and is a day with a class or a record (past, today or future)
            # future is clickable so that "No class" can be marked before the day
            # out is left out for not being in the course period, none for being a day without classes and holiday for being a holiday
            clickable = in_month and info["type"] in ["present", "missed", "partial", "noclass", "pending", "future"]

            # puts the day's information together in a dictionary for the template to use
            days.append({
                "date": day,
                "in_month": in_month,
                "info": info,
                "clickable": clickable,
            })
        weeks.append(days) # adds the days
    return weeks # returns the list of weeks