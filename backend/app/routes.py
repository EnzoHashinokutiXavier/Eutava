from datetime import date
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from app.decorators import login_required
from app.models import get_course, get_courses, get_holidays, build_course, create_course, get_schedule, set_attendance, update_course, update_schedule, delete_attendance, delete_course
from app.attendance import course_stats, holiday_classes, parse_month, shift_month, format_month, month_grid

# decision: Blueprint was chosen to organize the course-related routes, separating them from the authentication and user routes.

bp = Blueprint("courses", __name__, url_prefix="/courses")

WARN_AT = 75  # % of absences used from which the status becomes "warn"
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"] # days of the week

# GET /courses: list courses, with the status coming from course_stats (safe/warn/risk)
@bp.route("/")
@login_required
def list_courses():
    today = date.today()
    courses = []
    user_holidays = get_holidays(session["user_id"])  # fetched only once, they apply to all courses
    for row in get_courses(session["user_id"]):
        course = build_course(row, user_holidays)
        stats = course_stats(course, today, WARN_AT)  # {"used", "max", "status"}
        courses.append({"id": row[0], "name": course.name, "schedule": course.schedule, **stats}) # unpacks the stats dictionary into the course dictionary, adding the keys "used", "max" and "status"
    return render_template("courses.html", courses=courses)

# GET/POST /courses/new: create course (name, absence limit, default presence, dates and the weekdays with number of classes)
@bp.route("/new", methods=["GET", "POST"])
@login_required
def new_course():
    if request.method == "GET":
        return render_template("new_course.html", weekdays=WEEKDAYS) # sends form

    # POST: gets the form data and creates the course
    name = request.form.get("name", "").strip() # "" is used to avoid None, which would break strip()
    default_presence = request.form.get("default_presence") == "on" # checkbox only sends when checked

    # gets the weekdays with number of classes, which come from the form as "Monday": "2", "Tuesday": "", etc
    try:
        absence_limit = int(request.form.get("absence_limit", "")) # absence limit
        start_date = date.fromisoformat(request.form.get("start_date", "")) # start date
        end_date = date.fromisoformat(request.form.get("end_date", "")) # end date
        # fromisoformat raises ValueError if the string is not in the YYYY-MM-DD format
        # AI usage: suggestion to use fromisoformat to convert the form's date strings into date objects, ensuring the dates are handled correctly in the backend.

    except ValueError:
        flash("Please fill in all fields with valid values", "error") # error message for the user
        return render_template("new_course.html", weekdays=WEEKDAYS), 400 # returns to the form with status 400 (bad request)

    # builds the schedule {weekday: qtd_classes} only with the days that have classes
    # AI usage: the following snippet of the function was adapted from an AI example to create a dictionary
    schedule = {}
    for i in range(7): # for each day of the week (0=Monday, 6=Sunday)
        count = request.form.get(f"classes_{i}", "").strip() # gets the number of classes for day i, if any
        if count:
            # checks whether it is a positive digit; if it is not, returns an error
            if not count.isdigit() or int(count) < 1: # first checks whether it is a digit so it doesn't break in the comparison with a number
                flash("Number of classes must be a positive number", "error")
                return render_template("new_course.html", weekdays=WEEKDAYS), 400
            # if it is valid, adds it to the schedule
            schedule[i] = int(count)

    # series of validations to ensure the form data is consistent
    if not name:
        flash("Please enter the course name", "error")
        return render_template("new_course.html", weekdays=WEEKDAYS), 400
    if absence_limit < 0:
        flash("Absence limit can't be negative", "error")
        return render_template("new_course.html", weekdays=WEEKDAYS), 400
    if end_date < start_date:
        flash("End date must be after start date", "error")
        return render_template("new_course.html", weekdays=WEEKDAYS), 400
    if not schedule:
        flash("Select at least one weekday with classes", "error")
        return render_template("new_course.html", weekdays=WEEKDAYS), 400

    # if everything is ok, creates the course in the database
    create_course(session["user_id"], name, absence_limit, default_presence, start_date, end_date, schedule)
    flash("Course created", "success")
    return redirect(url_for("courses.list_courses"))  # blueprint endpoint = "courses.<function>"

# GET /courses/<id>: course detail, with a calendar that uses day_info day by day
@bp.route("/<int:course_id>")
@login_required
def course_detail(course_id):

    row = get_course(course_id, session["user_id"]) # fetches the course from the database
    if row is None:
        flash("Course not found", "error")
        return redirect(url_for("courses.list_courses"))

    today = date.today()
    user_holidays = get_holidays(session["user_id"])
    course = build_course(row, user_holidays)
    stats = course_stats(course, today, WARN_AT)

    # gets the ?m= from the URL (can be None if it doesn't come) and converts it into (year, month)
    year, month = parse_month(request.args.get("m"), today)

    # calculates the previous and the next month for the arrow links
    prev_year, prev_month = shift_month(year, month, -1)
    next_year, next_month = shift_month(year, month, 1)

    return render_template(
        "course_detail.html",
        course=course,
        stats=stats,
        cancelled=holiday_classes(course),
        weeks=month_grid(course, year, month, today),          # the built calendar
        month_label=date(year, month, 1).strftime("%B %Y"),    # title: "September 2026"
        m=format_month(year, month),                           # current month: "2026-09"
        prev_m=format_month(prev_year, prev_month),            # ‹ arrow:       "2026-08"
        next_m=format_month(next_year, next_month),            # › arrow:       "2026-10"
    )

# GET/POST /courses/<id>/edit: edit course (name, absence limit, default presence, dates and the weekdays with number of classes)
@bp.route("/<int:course_id>/edit", methods=["GET", "POST"])
@login_required
def edit_course(course_id):
    row = get_course(course_id, session["user_id"]) # fetches the course from the database

    # if the course doesn't exist, goes back to the courses page with an error message
    if row is None:
        flash("Course not found", "error")
        return redirect(url_for("courses.list_courses"))

    # fetches the course's schedule from the database
    schedule = get_schedule(course_id) 

    # GET: renders the form with the course data
    if request.method == "GET":
        return render_template("edit_course.html", weekdays=WEEKDAYS, course=row, schedule=schedule)

    # POST: gets the form data and updates the course

    name = request.form.get("name", "").strip()
    default_presence = request.form.get("default_presence") == "on"

    try:
        absence_limit = int(request.form.get("absence_limit", ""))
        start_date = date.fromisoformat(request.form.get("start_date", ""))
        end_date = date.fromisoformat(request.form.get("end_date", ""))
    except ValueError:
        flash("Please fill in all fields with valid values", "error")
        return render_template("edit_course.html", weekdays=WEEKDAYS, course=row, schedule=schedule), 400

    new_schedule = {}
    for i in range(7):
        count = request.form.get(f"classes_{i}", "").strip()
        if count:
            if not count.isdigit() or int(count) < 1:
                flash("Number of classes must be a positive number", "error")
                return redirect(url_for("courses.edit_course", course_id=course_id))
            new_schedule[i] = int(count)

    # if any field is missing, goes back to the course edit page with an error message
    if not name:
        flash("Please enter the course name", "error")
        return redirect(url_for("courses.edit_course", course_id=course_id))
    if absence_limit < 0:
        flash("Absence limit can't be negative", "error")
        return redirect(url_for("courses.edit_course", course_id=course_id))
    if end_date < start_date:
        flash("End date must be after start date", "error")
        return redirect(url_for("courses.edit_course", course_id=course_id))
    if not new_schedule:
        flash("Select at least one weekday with classes", "error")
        return redirect(url_for("courses.edit_course", course_id=course_id))

    # if everything is ok, updates the course in the database
    ok = update_course(course_id, session["user_id"], name, absence_limit, default_presence, start_date, end_date)
    if not ok or not update_schedule(course_id, new_schedule):
        flash("Error updating course", "error")
        return redirect(url_for("courses.edit_course", course_id=course_id))


    flash("Course updated", "success")
    return redirect(url_for("courses.course_detail", course_id=course_id))

# POST /courses/<id>/delete: removes the course (schedule and attendance go along through ON DELETE CASCADE)
@bp.route("/<int:course_id>/delete", methods=["POST"])
@login_required
def remove_course(course_id):
    # delete_course already filters by user_id, so a user cannot delete another user's course
    deleted = delete_course(course_id, session["user_id"])
    if deleted:
        flash("Course deleted", "success")
    else:
        flash("Course not found", "error")
    return redirect(url_for("courses.list_courses"))

# decides where to go back to after saving an attendance
# it is not a route, it is just a helper function
def back(course_id):

    # the calendar modal sends a hidden field "m" with the month (e.g.: "2026-09")
    # the home forms don't send it, so m is ""
    m = request.form.get("m", "").strip()

    # came from the calendar: goes back to the course page, in the same month
    if m:
        return redirect(url_for("courses.course_detail", course_id=course_id, m=m))
    # came from the home: goes back to the home
    return redirect(url_for("home"))

# POST /courses/<id>/attendance: mark attendance or absence on a day
@bp.route("/<int:course_id>/attendance", methods=["POST"])
@login_required
def mark_attendance(course_id):

    # check whether the course exists and belongs to the logged-in user
    row = get_course(course_id, session["user_id"])
    # if it doesn't exist, goes back to the courses page with an error message
    if row is None:
        flash("Course not found", "error")
        return redirect(url_for("courses.list_courses"))

    # get form data
    try:
        # AI usage: identify inconsistency (already solved)
        day = date.fromisoformat(request.form.get("date", "")) # date.fromisoformat raises ValueError if the string is not in the YYYY-MM-DD format
        qtd_classes = int(request.form.get("qtd_classes", ""))
        absences = int(request.form.get("absences", "0")) # 0 if not sent
    except ValueError:
        flash("Please fill in all fields with valid values", "error")
        return back(course_id)

    # check whether the date is within the course period
    start_date = row[4] # start_date comes from the database
    end_date = row[5] # end_date comes from the database
    
    if day < start_date or day > end_date:
        flash("Date is outside the course period", "error")
        return back(course_id)

    # clear button removes the record and goes back to the default behavior (the course's default presence)
    if request.form.get("action") == "clear":
        delete_attendance(course_id, day)
        flash("Attendance cleared for this day", "success")
        return back(course_id)

    # "No class" button, which indicates there was no class on the day, saves with 0 classes (day_info treats it as "noclass")
    if request.form.get("action") == "noclass":
        qtd_classes = 0
        absences = 0

    # validations equal to the database ones (qtd_classes >= 0, absences >= 0, absences <= qtd_classes
    if qtd_classes < 0:  
        flash("Number of classes can't be negative", "error")
        return back(course_id)
    if absences < 0 or absences > qtd_classes:
        flash("Number of absences must be between 0 and number of classes", "error")
        return back(course_id)

    # saves to the database (updates if it already exists, inserts if it doesn't)
    if set_attendance(course_id, day, qtd_classes, absences) is None:
        flash("Error saving attendance", "error")
        return back(course_id)

    # if everything goes right
    flash("Attendance saved", "success")
    return back(course_id)