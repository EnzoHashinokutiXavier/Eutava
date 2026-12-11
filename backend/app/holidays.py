from datetime import date
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from app.decorators import login_required
from app.models import add_holiday, get_holidays, delete_holiday, holiday_overlaps

# decision: holidays got their own blueprint because they belong to the user, not to a course
bp = Blueprint("holidays", __name__, url_prefix="/holidays")

# AI usage: reviewed the code and suggested improvements, such as creating a show_form_error function to avoid code repetition when showing error messages in the holidays form.

# GET /holidays: lists the user's holidays and shows the registration form
@bp.route("/")
@login_required
def list_holidays():
    holidays = get_holidays(session["user_id"])  # list of tuples (holiday_id, start_date, end_date, description)
    return render_template("holidays.html", holidays=holidays)

# shows the holidays page again with an error message
# the 400 status tells the browser that the form had a problem
# what the user typed stays in the form (the template reads request.form)
def show_form_error(user_id, message):
    flash(message, "error")
    holidays = get_holidays(user_id)
    return render_template("holidays.html", holidays=holidays), 400


# POST /holidays: registers a holiday (applies to all of the user's courses)
@bp.route("/", methods=["POST"])
@login_required
def create_holiday():
    user_id = session["user_id"]

    # get what the user typed
    description = request.form.get("description", "").strip()
    start_text = request.form.get("start_date", "")
    end_text = request.form.get("end_date", "").strip()

    # convert the texts into dates
    try:
        start_date = date.fromisoformat(start_text)

        if end_text == "":
            end_date = start_date  # no end date = single-day holiday
        else:
            end_date = date.fromisoformat(end_text)

    except ValueError:  # happens when the date is empty or in the wrong format
        return show_form_error(user_id, "Please fill in all fields with valid values")

    # validate the data
    if description == "":
        return show_form_error(user_id, "Please enter a description")
    if end_date < start_date:
        return show_form_error(user_id, "End date must be after start date")
    if holiday_overlaps(user_id, start_date, end_date):
        return show_form_error(user_id, "There is already a holiday on one of these days")

    # save to the database
    new_holiday = add_holiday(start_date, end_date, description, user_id)
    if new_holiday is None:
        return show_form_error(user_id, "Error saving holiday")

    flash("Holiday added", "success")
    return redirect(url_for("holidays.list_holidays"))

# POST /holidays/<id>/delete: removes a user's holiday
@bp.route("/<int:holiday_id>/delete", methods=["POST"])
@login_required
def remove_holiday(holiday_id):
    # delete_holiday already filters by user_id, so a user cannot delete another user's holiday
    if delete_holiday(session["user_id"], holiday_id):
        flash("Holiday removed", "success")
    else:
        flash("Holiday not found", "error")
    return redirect(url_for("holidays.list_holidays"))