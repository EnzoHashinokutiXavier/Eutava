from pathlib import Path
from flask import Flask, render_template, redirect, url_for, request, session, flash
from datetime import date, timedelta
from app.db import init_db
from app.decorators import login_required
from app.routes import bp as courses_bp, WARN_AT
from app.holidays import bp as holidays_bp
from app.models import create_user, get_user, get_user_hash, get_user_info, update_user_hash, update_user_name, update_user_email, delete_user, get_courses, get_holidays, build_course
from app.attendance import day_info, course_stats
from app.security import hash_password, verify_password
from psycopg.errors import OperationalError
from dotenv import load_dotenv
import os
from email_validator import validate_email, EmailNotValidError
from flask_wtf.csrf import CSRFProtect, CSRFError

# loads environment variables from .env into the operating system environment
load_dotenv()

# os reads environment variables from the .env file
SECRET_KEY = os.environ["SECRET_KEY"]
# find the path of the project root directory, which is the parent of the backend directory
BASE_DIR = Path(__file__).resolve().parent.parent.parent  # backend/app -> backend -> project root
# defines the frontend templates and static files directories
TEMPLATES_DIR = BASE_DIR / "frontend" / "templates"
# defines the frontend static files directory
STATIC_DIR = BASE_DIR / "frontend" / "static"

# initializes the Flask app with the templates and static files directories defined above
app = Flask(__name__, template_folder=str(TEMPLATES_DIR), static_folder=str(STATIC_DIR))
app.secret_key = SECRET_KEY
app.permanent_session_lifetime = timedelta(days=2) # how long the session is stored so you don't need to log in every time you close the browser
app.register_blueprint(courses_bp) # course routes (/courses) defined in routes.py
app.register_blueprint(holidays_bp) # holiday routes (/holidays) defined in holidays.py

# CSRF is an attack from another site; the CSRF token solves it by generating a hidden token in the html
csrf = CSRFProtect(app) # requires a valid csrf_token on every POST/PUT/PATCH/DELETE

# AI usage: the AI identified a security gap in the site, which could allow a malicious site to make requests on behalf of the logged-in user, such as deleting courses or marking absences. To solve this, the CSRF token was implemented, which is a unique token generated for each user session and included in all forms. The server checks this token on each request to ensure the request came from the site itself and not from an external site.

# CLI command to initialize the database
@app.cli.command("init-db")
def init_db_command():
    init_db()
    print("Database initialized successfully")

# AI usage: while looking for flaws, the AI recommended using global handlers to handle database connection errors and CSRF errors, ensuring the user receives a friendly message and the system does not expose technical details. In addition, the AI suggested implementing email validation in user registration to avoid invalid emails and improve the system's security.

# Global handler for database connection failures: re-renders the page of the route that failed with status 503
@app.errorhandler(OperationalError)
def handle_db_error(error): 
    # %s in app.logger.exception is replaced by request.path, which is the route that caused the error. This helps identify where the error occurred in the server log.
    app.logger.exception("Database error on %s", request.path) # AI usage: line suggested in an AI recommendation to log the database error with details for debugging without exposing sensitive information
    flash("Internal server error", "error")
    # decision: only login and register have their own template. The account routes (settings, name, email, password, delete) are not included here because settings.html needs name and email, which the handler doesn't have
    templates = {"login": "login.html", "register": "register.html"}
    # routes with a form go back to their own page
    template = templates.get(request.endpoint)
    if template is None: # routes that don't have a defined template return only status 503
        return "Service unavailable", 503
    return render_template(template), 503

# The database and CSRF error handlers don't have tests in test_main.py but were tested manually by turning off the database

# Handler for missing/invalid/expired CSRF token: goes back to the form with an error message, or returns 400 if it is not a form route
@app.errorhandler(CSRFError)
def handle_csrf_error(error):
    app.logger.warning("CSRF error on %s: %s", request.path, error.description) # logs the CSRF error for debugging, but doesn't show details to the user
    flash("Your session expired, please try again", "error")
    templates = {"login": "login.html", "register": "register.html"}
    template = templates.get(request.endpoint)
    if template is None:
        return "Bad request", 400
    return render_template(template), 400

# Home page
@app.route("/")
@login_required
def home():
    today = date.today()
    user_holidays = get_holidays(session["user_id"])  # fetched only once, they apply to all courses

    today_courses = []  # courses that have something today: pending class, class already marked or holiday
    all_courses = []    # all courses, with the absences used ("All courses" card)
    for row in get_courses(session["user_id"]):
        course = build_course(row, user_holidays)

        stats = course_stats(course, today, WARN_AT)  # {"used", "max", "status"}
        all_courses.append({"id": row[0], "name": course.name, "left": stats["max"] - stats["used"], **stats}) # unpacks the stats dictionary into the course dictionary, adding the keys "used", "max" and "status"

        # finds out what the course has today: pending class, marked class, holiday, nothing...
        info = day_info(course, today, today)
        day_type = info["type"]

        # how many classes this course has on today's weekday (0 = none)
        classes_today = course.schedule.get(today.weekday(), 0)

        # starts assuming that the course will appear in "Today's classes"
        show = True

        # "none" = no class today, "out" = outside the course period
        if day_type == "none" or day_type == "out":
            show = False

        # the holiday applies to all courses, so it only shows if the course would have a class today
        if day_type == "holiday" and classes_today == 0:
            show = False

        if show:
            today_courses.append({"id": row[0], "name": course.name, **info}) # unpacks the info dictionary into the course dictionary, adding the keys "type", "schedules", "absences" and possibly "desc" and "auto"

    # the ones with fewer absences left appear first
    all_courses.sort(key=lambda c: c["left"]) # lambda is a function that receives a course in c and returns c["left"], which is the number of remaining absences. sort orders the list of courses by the returned value of the course's number of remaining absences
    # AI usage: snippet adapted from an example of how to use lambda to sort a list of dictionaries in Python

    return render_template("index.html", user=session["user"], today=today, courses=today_courses, all_courses=all_courses)

# GET receives the form and, when filled in, sends it via POST
@app.route("/login", methods=["POST", "GET"])
def login():
    if request.method == "GET":
        if "user_id" in session:
            flash("You're already logged in!", "info")
            return redirect(url_for("home"))
        return render_template("login.html")
        
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    if (len(email) == 0) or (len(password) == 0):
        flash("Please fill in all fields", "error")
        return render_template("login.html"), 400
    
    user = get_user(email)

    if user is None or not verify_password(user[2], password):
        flash("Invalid email or password", "error")
        return render_template("login.html"), 401

    user_id, name, _ = user

    # AI usage: recommendation to clear the session before logging in as protection against "session fixation"
    session.clear()
    session.permanent = True
    session["user_id"] = user_id
    session["user"] = name

    return redirect(url_for("home"))

# user registration: GET shows the form, POST validates and creates the user
@app.route("/register", methods=["POST", "GET"])
def register():
    if request.method == "GET":
        return render_template("register.html")

    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    # AI usage: identify that checking the empty fields after validating the email would result in an incorrect error message
    if (len(name) == 0) or (len(email) == 0) or (len(password) == 0):
        flash("Please fill in all fields", "error")
        return render_template("register.html"), 400

    # Validate email
    try:
        # validate_email returns an object with the validated email if it is valid; otherwise it raises EmailNotValidError
        info = validate_email(email, check_deliverability=False) 
        # !!!! True makes a DNS query on every registration. Without internet, or if the DNS fails, the registration of a valid email is refused. In development or in tests, it is worth using False !!!!!!!!

        email = info.normalized # the gmail is not checked for whether it is active, only whether the format is valid with an existing domain
        # changed from .email to .normalized because .email is deprecated and will stop working soon. .normalized returns the same value as .email, but it is the currently recommended method
    except EmailNotValidError:
        flash("Please enter a valid email address", "error")
        return render_template("register.html"), 400

    if (len(password) < 8):
        flash("Password must be at least 8 characters long", "error")
        return render_template("register.html"), 400

    hashed = hash_password(password)
    user_id = create_user(name, email, hashed)

    if user_id is None:
        flash("This email is already registered", "error")
        return render_template("register.html"), 409

    flash("Account created", "success")
    return redirect(url_for("login"))

# AI usage: analysis of the code and identification of problems that led to the following decisions
# decision: the account forms (name, email, password and delete account) are all in settings.html, so the routes below only accept POST and the GET is the settings route.
# decision: in case of error the routes redirect to settings instead of render_template(..., 400). Reasons:
# - settings.html needs name and email, and the GET settings route already fetches this data from the database (no need to repeat it on each error)
# - Post/Redirect/Get pattern: if the user presses F5 after the error, the browser doesn't resend the form with the passwords
# - the flash survives the redirect, so the error message appears normally
# - downside: the response becomes 302 instead of 400/401. For the user nothing changes, only for whoever looks at the HTTP status

# Password change: POST validates and updates, always goes back to settings (the form is in settings.html)
@app.route("/account/password", methods=["POST"])
@login_required
def change_password():
    current = request.form.get("current_password", "") # user types the current password
    new = request.form.get("new_password", "") # user types the new password
    confirm = request.form.get("confirm_password", "") # types the new password again

    # empty field check
    if len(current) == 0:
        flash("Please enter the current password", "error")
        return redirect(url_for("settings"))
    if len(new) == 0:
        flash("Please enter the new password", "error")
        return redirect(url_for("settings"))
    if len(confirm) == 0:
        flash("Please confirm new password", "error")
        return redirect(url_for("settings"))

    # gets the user from the session and their password hash
    user_id = session["user_id"]
    hashed = get_user_hash(user_id)

    # session points to a user that no longer exists (account deleted / database recreated)
    # this only happens when the session still exists but the account no longer exists. For example, the account was deleted while the user stayed logged in (the cookie lasts 2 days), or the database was recreated with init-db
    # AI usage: identify a possible problem with a user that no longer exists
    if hashed is None:
        session.clear()
        flash("Your session is no longer valid, please log in again", "error")
        return redirect(url_for("login"))

    # if the current password is wrong
    if not verify_password(hashed, current):
        flash("Current password is incorrect", "error")
        return redirect(url_for("settings"))

    # if the password is shorter than eight characters
    if len(new) < 8:
        flash("Password must be at least 8 characters long", "error")
        return redirect(url_for("settings"))

    # if the confirmation is typed wrong
    if new != confirm:
        flash("Passwords do not match", "error")
        return redirect(url_for("settings"))

    # if the new password is the old password
    if verify_password(hashed, new):
        flash("New password must be different from the current one", "error")
        return redirect(url_for("settings"))

    # updates the password and goes back to settings
    update_user_hash(user_id, hash_password(new))
    flash("Password changed successfully", "success")
    return redirect(url_for("settings"))

# Settings: shows the current name and email and the account forms
@app.route("/account/settings")
@login_required
def settings():
    info = get_user_info(session["user_id"])
    if info is None:  # same orphaned session case as in change_password
        session.clear()
        flash("Your session is no longer valid, please log in again", "error")
        return redirect(url_for("login"))
    name, email = info
    return render_template("settings.html", name=name, email=email)

# Name change: POST validates and updates, always goes back to settings
@app.route("/account/name", methods=["POST"])
@login_required
def change_name():
    name = request.form.get("name", "").strip()

    if len(name) == 0:
        flash("Please enter your name", "error")
        return redirect(url_for("settings"))

    # rowcount 0 = user no longer exists (orphaned session)
    if not update_user_name(session["user_id"], name):
        session.clear()
        flash("Your session is no longer valid, please log in again", "error")
        return redirect(url_for("login"))

    # decision: the name is also stored in session["user"] (set at login) and the home shows this value, so it is updated here for the new name to appear without needing to log in again
    session["user"] = name
    flash("Name changed successfully", "success")
    return redirect(url_for("settings"))

# Email change: POST validates and updates, always goes back to settings
# decision: changing the email requires the current password, because the email is the account login. Without it, someone with access to the logged-in browser could change the email and take over the account
@app.route("/account/email", methods=["POST"])
@login_required
def change_email():
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    # empty field check
    if len(email) == 0 or len(password) == 0:
        flash("Please fill in all fields", "error")
        return redirect(url_for("settings"))

    user_id = session["user_id"]
    hashed = get_user_hash(user_id)

    # session points to a user that no longer exists
    if hashed is None:
        session.clear()
        flash("Your session is no longer valid, please log in again", "error")
        return redirect(url_for("login"))

    # if the password is wrong
    if not verify_password(hashed, password):
        flash("Incorrect password", "error")
        return redirect(url_for("settings"))

    # decision: same validation as register (lower + validate_email without checking DNS), so the saved email always has the same format and login keeps working
    try:
        email = validate_email(email, check_deliverability=False).normalized
    except EmailNotValidError:
        flash("Please enter a valid email address", "error")
        return redirect(url_for("settings"))

    # if the new email is the same as the current one
    info = get_user_info(user_id)
    if info is not None and info[1] == email:
        flash("New email must be different from the current one", "error")
        return redirect(url_for("settings"))

    # decision: doesn't use email_exists() before the UPDATE because between the query and the UPDATE another registration could use the same email. The database UNIQUE rule guarantees this and update_user_email returns None when it is violated
    if update_user_email(user_id, email) is None:
        flash("This email is already registered", "error")
        return redirect(url_for("settings"))

    flash("Email changed successfully", "success")
    return redirect(url_for("settings"))

# Delete account: POST confirms with the password and deletes (the form is in settings.html)
@app.route("/account/delete", methods=["POST"])
@login_required
def delete_account():
    password = request.form.get("password", "") # password from the form
    user_id = session["user_id"] # session id

    # if no password is typed
    if len(password) == 0:
        flash("Please enter your password", "error")
        return redirect(url_for("settings"))

    hashed = get_user_hash(user_id) # user's hash

    # session points to a user that no longer exists (account deleted / database recreated)
    if hashed is None:
        session.clear()
        flash("Your session is no longer valid, please log in again", "error")
        return redirect(url_for("login"))

    # if the password is wrong
    if not verify_password(hashed, password):
        flash("Incorrect password", "error")
        return redirect(url_for("settings"))

    # deletes user
    delete_user(user_id)
    session.clear()
    flash("Your account was deleted", "info")
    return redirect(url_for("login"))

# Clears session
@app.route("/logout")
def logout():
    if "user" in session:
        session.clear()
        flash("Logged out successfully!", "info")
    return redirect(url_for("login"))

# Only runs the web server when executed directly from main.py
if __name__ == "__main__":
    app.run(debug=True) 