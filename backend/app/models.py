from app.db import get_connection
from psycopg.errors import UniqueViolation, CheckViolation
from app.attendance import Course

# with get_connection() returns the connection to the database
# with conn.cursor() creates a cursor to execute SQL commands
# cur.execute() executes the SQL command on the cursor
# cur.fetchone() returns the first row of the query result
# cur.fetchall() returns all rows of the query result

# UniqueViolation is an exception raised when an operation violates the database's unique constraint
# CheckViolation is an exception raised when an operation violates the database's check constraint

# get_course and get_courses return each course as a tuple in this order:
# (course_id, name, absence_limit, default_presence, start_date, end_date)
#  position 0  1     2              3                 4           5


# AI usage: identify unimplemented functions that could be needed for the system to work, find flaws in the functions' logic and suggest improvements

# check whether the user exists
def user_exists(username):
    # whether username exists in the database
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM users WHERE name = %s", (username,))
            return cur.fetchone() is not None

# check whether the email is already registered
def email_exists(email):
    # whether email exists in the database
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM users WHERE email = %s", (email,))
            return cur.fetchone() is not None

# create user
def create_user(username, email, password_hash):
    # Creates a new user in the database
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("INSERT INTO users (name, email, hash_password) VALUES (%s, %s, %s) RETURNING user_id",(username, email, password_hash))
                return cur.fetchone()[0]
    # error from the validation of the database's unique rule
    except UniqueViolation:
        return None

# get the user's id by email
def get_user(email):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT user_id, name, hash_password FROM users WHERE email = %s",(email,))
            return cur.fetchone()

# get hash by id
def get_user_hash(user_id):
    # Gets the hash from the database
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT hash_password FROM users WHERE user_id = %s", (user_id,))
            row = cur.fetchone()
            return row[0] if row else None

# update the user's hash by id
def update_user_hash(user_id, new_hash):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("UPDATE users SET hash_password = %s WHERE user_id = %s", (new_hash, user_id))
            return cur.rowcount == 1

# get name and email by id (used on the settings page)
def get_user_info(user_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT name, email FROM users WHERE user_id = %s", (user_id,))
            return cur.fetchone()  # (name, email) or None if the user does not exist

# update the user's name by id
def update_user_name(user_id, new_name):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("UPDATE users SET name = %s WHERE user_id = %s", (new_name, user_id))
            return cur.rowcount == 1 

# update the user's email by id
def update_user_email(user_id, new_email):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("UPDATE users SET email = %s WHERE user_id = %s", (new_email, user_id))
                return cur.rowcount == 1
    # email already registered to another account (database unique rule)
    except UniqueViolation:
        return None
    
# delete user by id
def delete_user(user_id):
    # Deletes the user from the database
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM users WHERE user_id = %s", (user_id,))
            return cur.rowcount == 1

# creates the course in the database linked to the user and also already inserts the weekdays when there are classes and how many classes
def create_course(user_id, name, absence_limit, default_presence, start_date, end_date, schedule):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO courses (user_id, name, absence_limit, default_presence, start_date, end_date)"
                " VALUES (%s,%s,%s,%s,%s,%s) RETURNING course_id", 
                (user_id, name, absence_limit, default_presence, start_date, end_date))
            course_id = cur.fetchone()[0]
            for weekday, qtd_classes in schedule.items():
                cur.execute(
                    "INSERT INTO schedule (course_id, weekday, qtd_classes)"
                    " VALUES (%s, %s, %s)",
                    (course_id, weekday, qtd_classes)
                )
            return course_id

# lists the user's courses (returns a list of tuples [...])
def get_courses(user_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT course_id, name, absence_limit, default_presence, start_date, end_date "
                " FROM courses WHERE user_id = %s ORDER BY name", 
                (user_id, ))
            return cur.fetchall()

# lists the data of a course and returns a tuple with 6 elements
def get_course(course_id, user_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT course_id, name, absence_limit, default_presence, start_date, end_date"
                " FROM courses WHERE course_id = %s AND user_id = %s",
                (course_id, user_id)
            )
            return cur.fetchone()

# lists the weekdays on which the course has classes; returns a dict {...} with int keys and int values
def get_schedule(course_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT weekday, qtd_classes FROM schedule WHERE course_id = %s", (course_id, )
            )
            return dict(cur.fetchall()) # dict creates a dictionary from the list of tuples returned by fetchall()

# records or updates a student's attendance/absence record on a specific date
def set_attendance(course_id, date, qtd_classes, absences):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO attendance (course_id, date, qtd_classes, absences)"
                    " VALUES (%s, %s, %s, %s) ON CONFLICT (course_id, date) DO UPDATE"
                    " SET qtd_classes = EXCLUDED.qtd_classes, absences = EXCLUDED.absences"
                    " RETURNING attendance_id",
                    (course_id, date, qtd_classes, absences)
                )
                return cur.fetchone()[0]
    except CheckViolation:
        return None
    # AI usage: suggestion to use ON CONFLICT, DO UPDATE and EXCLUDED to update the existing record instead of creating a new one, ensuring there are no duplicates in the database
    # ON CONFLICT: when there is a unique key conflict
    # DO UPDATE: updates the existing record
    # EXCLUDED: refers to the values that were passed to the INSERT but were not inserted because of the conflict

# Fetches attendance by course_id and returns the columns (date, qtd_classes and absences)
def get_attendances(course_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT date, qtd_classes, absences FROM attendance WHERE course_id = %s",
                (course_id, )
            )
            return {day: (qtd_classes, absences) for day, qtd_classes, absences in cur.fetchall()} 
            # returns day as the key and a tuple (qtd_classes, absences) as the value, creating a dictionary {date: (qtd_classes, absences), ...}
            # for day, qtd_classes, absences in cur.fetchall() goes through each row returned by fetchall() and unpacks the values into day, qtd_classes and absences
            # AI usage: snippet adapted from an AI example

# Deletes the attendance from the database using course_id and date
def delete_attendance(course_id, date):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "DELETE FROM attendance WHERE course_id = %s AND date = %s",
                (course_id, date)
            )
            return cur.rowcount == 1
        
# Holidays: add_holiday, get_holidays and delete_holiday
def add_holiday(start_date, end_date, description, user_id):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO holidays (user_id, description, start_date, end_date)"
                    " VALUES (%s, %s, %s, %s)"
                    " RETURNING holiday_id",
                    (user_id, description, start_date, end_date)
                )
                return cur.fetchone()[0]
    except CheckViolation:
        return None

def get_holidays(user_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT holiday_id, start_date, end_date, description FROM holidays WHERE user_id = %s"
                " ORDER BY start_date",
                (user_id, )
            )
            return cur.fetchall()

def delete_holiday(user_id, holiday_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "DELETE FROM holidays WHERE holiday_id = %s AND user_id = %s",
                (holiday_id, user_id)
            )
            return cur.rowcount == 1

# checks whether there is already a holiday covering any day of the range
def holiday_overlaps(user_id, start_date, end_date):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT 1 FROM holidays WHERE user_id = %s AND start_date <= %s AND end_date >= %s",
                (user_id, end_date, start_date)
            )
            # start_date <= end AND end_date >= start works because if there is an overlap, at least one of the days of the existing holiday's range will be inside the new holiday's range
            found = cur.fetchone()  # one row if found, None if not found
            
    if found is None:
        return False  # no holiday in the way
    else:
        return True   # there is already a holiday in this range
    
# Courses: update_course, delete_course and update_schedule
def update_course(course_id, user_id, name, absence_limit, default_presence, start_date, end_date):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE courses SET name = %s, absence_limit = %s, default_presence = %s, start_date = %s, end_date = %s"
                    " WHERE  course_id = %s AND user_id = %s",
                    (name, absence_limit, default_presence, start_date, end_date, course_id, user_id)
                )
                return cur.rowcount == 1
    except CheckViolation:
        return None

def delete_course(course_id, user_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "DELETE FROM courses WHERE course_id = %s AND user_id = %s",
                (course_id, user_id)
            )
            return cur.rowcount == 1

# Updates the course's schedule by deleting the old one and inserting the new one; returns True on success, False on check violation
def update_schedule(course_id, schedule):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM schedule WHERE course_id = %s", (course_id, ))
                for weekday, qtd_classes in schedule.items():
                    cur.execute(
                        "INSERT INTO schedule (course_id, weekday, qtd_classes)"
                        " VALUES (%s, %s, %s)",
                        (course_id, weekday, qtd_classes)
                    )
                return True
    except CheckViolation:
        return False
    
# builds and returns the course object including name, max_abs, default_present, start_date, end_date, schedule, attendances and holidays
def build_course(row, user_holidays):
    course_id, name, absence_limit, default_presence, start_date, end_date = row

    holidays = []

    # receives the user's holidays already fetched from the database and builds the list without the holiday_id
    for _, start, end, desc in user_holidays:
        holidays.append((start, end, desc))
    
    return Course(
        name=name,
        max_abs=absence_limit,
        default_present=default_presence,
        start_date=start_date,
        end_date=end_date,
        schedule=get_schedule(course_id),
        attendances=get_attendances(course_id),
        holidays=holidays
    )
