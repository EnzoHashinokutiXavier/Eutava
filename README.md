# Eutava
#### Video Demo:  [Final Project Video - CS50x](https://www.youtube.com/watch?v=7M7oyE2nNZ0)
#### Description:
**Eutava** is a website built so that students can keep track of how many absences they have in their academic life.   

Absences are extremely important in a student's life, because if they let them go past the limit, the student can fail a course regardless of their performance in assignments and exams.
During college, we (Enzo and Augusto) realized that we could not rely on the college's website to check how many absences we had in each course of our program, because it depended on when the professors entered the absences into the system.
One way to try to deal with this problem is to use spreadsheets to write down the days you attended class or not, but this requires the student to calculate the total number of absences and how many more classes they can still miss, and there is a high chance that on many days the student will forget to write it down in the spreadsheet. In other words, it is an exhausting path with a high chance of being abandoned.

Since we are both Software Engineering students, we decided we could build an easily accessible solution to this problem with a website. With the knowledge acquired in CS50, we brought this approach to build our final project for the course, working as a team to strengthen our experience and portfolios.
Eutava was designed to make it easier for students to keep track of the absences in the courses of their program. The student selects whether they prefer each class day of their courses to be automatically marked as present or absent, and can change the record of any day at any time.
The website also calculates for the student how many absences of the limit they have already used and how many they still have available, so they can easily plan their routine and not end up exceeding the absence limit because of a lack of control.
 
The name Eutava comes from "eu tava", an informal way of saying "eu estava (presente)" ("I was (present)") in Brazilian Portuguese.  
The home page shows today's classes, letting the user mark attendance with one click, and next to it a summary of all courses, each with a status (Safe, Warning or At risk), starting with the ones closest to the limit. This way, the student sees first which courses need the most attention.

**This project was made as the CS50x (Harvard) final project by students Enzo Hashinokuti and Augusto Corrêa. It served as an opportunity to study and experiment with new technologies, as well as a project to showcase in our portfolios for the teamwork carried out throughout the entire development.**

---

<img src="https://avatars.githubusercontent.com/u/197978282?v=4" width="100" height="100" />

Name: Enzo Hashinokuti Xavier  
Github: [EnzoHashinokutiXavier](https://github.com/EnzoHashinokutiXavier)  
LinkedIn: [Enzo Hashinokuti Xavier](https://www.linkedin.com/in/enzo-hashinokuti-xavier-33a267365/)  
edX Account: Enzo_HX  
City: Dourados-MS (Brasil/Brazil)  

---

<img src="https://avatars.githubusercontent.com/u/64938228?v=4" width="100" height="100" />

Name: Augusto Corrêa  
Github: [Augustbr01](https://github.com/Augustbr01)  
LinkedIn: [Augusto Corrêa](https://www.linkedin.com/in/augusto-corr%C3%AAa/)  
edX Account: AugustoCorrea_  
City: Dourados-MS (Brasil/Brazil)  


## Features

### Interface

- **Sidebar**: sidebar with links to Today, Courses, Holidays and Settings, plus the "Add Course" button to create a course.
- **User card**: at the bottom of the sidebar, the user's name, an avatar with the initials of their name and the logout button are shown.
- **Light and dark mode**: button in the sidebar to switch the theme. The choice is saved in the browser's localStorage and is applied in the head before the page appears, so the screen doesn't flash.
- **Notice messages**: after each action, a flash message of success, error or information is shown.

### Account

- **Registration**: name, email and password. With email validation from the email-validator library and a password length check (minimum of 8 characters).
- **Email**: it is saved in lowercase and normalized on registration and when changing the email.
- **Login and logout**: passwords are stored with an Argon2 hash. If the user is already logged in and opens the login page, they are sent back to the home page with a notice.
- **Session**: the session lasts two days. The duration can be changed in `app.permanent_session_lifetime`, in [main.py](backend/app/main.py).
- **Protected pages**: only logged-in users can access the website's pages. Each user can only see, edit and delete their own courses and holidays.
- **Invalid session**: if the session points to an account that no longer exists (for example, deleted while the user was still logged in), it is cleared and the user is sent back to the login page.
- **Settings page**: 
  - **Change name**: the user can change the account name at any time
  - **Change email**: the user enters the new email and confirms the account password for security verification
  - **Change password**: asks for the current password and confirmation of the new password, and does not accept a new password equal to the current one.
  - **Account deletion**: asks for the password to confirm. When the account is deleted, all of the user's courses, attendance records and holidays are also automatically deleted from the database by the cascade.

### Courses

- **Information**: each course has a name, an absence limit, a default presence and a period set by a start date and an end date.
- **My courses**: /courses contains the cards with the status, the weekdays with classes, the absences bar and how many absences are left ("X left", "None left" or "X over" when the limit has been exceeded). With no courses registered, the "Create your first course" button appears.
- **Weekly schedule**: the user enters how many classes the course has on each weekday.
- **Validations**: the form requires the name, does not accept a negative absence limit or an end date before the start date, needs at least one weekday with classes, and the number of classes must be positive.
- **Edit**: the course information can be edited with a form that opens already filled in with the current data.
  - **Delete course**: on the edit screen it is possible to delete the course with a confirmation; the schedules and attendance records are deleted along with it by the cascade

### Attendance marking

- **Home page**: shows the day's classes. Each course has the options:
  - **Present**: present in all classes;
  - **Partial**: choose how many classes you missed (only appears when the course has 2 or more classes that day);
  - **Missed**: missed all of them;
  - **No class**: there was no class, the day doesn't count.
- **Undo**: removes the day's record and goes back to following the course's default presence.
- **Unmarked days**: automatically filled in with the course's default presence.
- **Course period**: it is not possible to mark attendance on a day outside the course's start and end dates.
- **Holidays**: On the home page, on a holiday, only the courses that would have class that day are shown.
- **Monthly calendar**: With the calendar, any day of the period can be marked.  
  - **View**: < > arrows to change the month. Each day has a color according to its type (present, partial, missed, no class, holiday...).  
  - **Clickable days**: holidays, days outside the course period or days without classes in the schedule do not open the modal.
  - **Future days**: can be marked as "No class" in advance.
  - **Day**: 
    - **Status**: the modal shows whether the day has already been marked, whether it hasn't been marked and is being counted by the default presence ("Not logged — counted as present/absent"), whether it is today and hasn't been marked yet, or whether it is a future day.
    - **Shortcuts**: Present / Absent / No class options.  
    - **- / + buttons**: adjust the number of classes held and the absences on the day.  
    - **Forecast**: "After saving: X of Y absences used" notice, which turns red when it goes over the limit.
    - **Reset**: "Reset to default" button, which only appears when the day has a saved record.

### Holidays and breaks

- **Holidays page**: registration form and list of the user's holidays. Accessed from the sidebar or from the "Manage Holidays" button on the course page.
- **Date**: a holiday can be a period (start and end, with the end date optional). Without an end date, it applies to a single day. In the list, a one-day holiday shows the date and the weekday, and a break shows the range and how many days it lasts.
- **Description**: text to remember later the reason there was no class that day.
- **Courses**: all courses on that day do not count toward the absence record.
- **Control**: The code does not accept a holiday whose range overlaps one that is already registered.
- **Remove**: the holidays created can be removed.


### Status and tracking

- **Absences**: each course shows how many have been used and how many are left.
- **Course status**: "Safe", "Warning" or "At risk"
- **Listing**: the summary on the home page lists all courses in ascending order of absences left, starting with the ones closest to the limit. On the Courses page, the cards appear in alphabetical order.
- **Course details page**:
  - Absences progress bar, with the message "X absences left", "No absences left" or "Limit exceeded by X".
  - Weekly schedule with the total number of classes per week.
  - Calendar.
  - **Classes cancelled by holidays**: lists the course's class days that fall on a holiday, with the reason, how many classes were cancelled on each day and the total lost.
  - **Attendance history**: 
    - Marked days appear from the most recent to the oldest, with the Present, Partial, Missed or No class badge.
    - Marked days that fall on a holiday appear with the "Holiday" badge.
  

## How attendance is calculated

Absences are counted per class on the day: missing a day with 2 classes uses up 2 absences from the limit.  
The calculation is in [attendance.py](backend/app/attendance.py).

### 1. Classification of each day

The `day_info` function checks, for each day, which type it fits into, taking into account the first case that matches:

1) Outside the course period: out (ignored)
2) Falls on a holiday or break: holiday (0 absences, even if the day has a record)
3) No class in the schedule and no record: none (0 absences)
4) Marked as no class: noclass (ignored)
5) Marked as present: present 
6) Marked with absences in all classes: missed (absences equal to the number of classes on the day)
7) Marked with absences in some of the classes: partial (absences equal to the number of classes entered)
8) No record, in the future: future
9) No record, today: pending (0 absences until the user marks it)
10) No record, in the past: follows the default presence 

- If a holiday is registered later, it cancels that day's classes even if they had already been marked.
- Today stays `pending` and does not count as an absence. The default presence is only applied when the day ends and it is still unmarked.
- When a record is undone, the record is deleted and the day goes back to rules 8 to 10.

### 2. Total absences

The `course_stats` function goes through every day of the course, from the start date to the end date, and adds up the absences of the days of type present, partial and missed.   
Absences left = limit - absences used.

### 3. Status

| Status | Condition |
| --- | --- |
| At risk | absences used >= limit |
| Warning | absences used >= 75% of the limit |
| Safe | below 75% of the limit |

The 75% is in the `WARN_AT` constant, in [routes.py](backend/app/routes.py), and can be changed directly there.

## Tech stack

### Backend

- **Python 3**: main language that runs the project.
- **Flask**: web framework chosen as the base of the website, handling the routes, the user session and the flash notice messages.
- **python-dotenv**: loads `DATABASE_URL` and `SECRET_KEY` from the .env file, so that passwords and keys are not in the code. Chosen as the solution to the problem of programming as a team with a public repository on GitHub.
- **calendar**: used to build the monthly calendar on the course details page. It returns the weeks of the month, already completing the first and last weeks with days from the previous and next months.

### Database

- **PostgreSQL**: stores users, courses, weekly schedule, attendance records and holidays. The integrity rules are kept in the database itself with the SQL features:
  - `CHECK` to prevent the number of absences from exceeding the number of classes.
  - `UNIQUE` so that each course has only one record per day.
  - `ON DELETE CASCADE` so that deleting the account deletes all of the user's data from the database.
- **psycopg 3**: used to connect Python to Postgres. The queries are written in plain SQL, with parameters to prevent SQL injection.

### Security

- **argon2-cffi**: generates password hashes with Argon2id to keep the data secure by not storing passwords in plain text.
- **Flask-WTF**: adds a CSRF token to all forms. 
- **email-validator**: checks whether the registration email has a valid format.

### Frontend

- **Jinja**: HTML templates generated on the server, with a base layout that the other pages inherit from.
- **Bootstrap 5**: responsive layout, components (navigation bar, buttons, dropdowns, progress bars) and the status colors.
- **Bootstrap Icons**: interface icons.
- **CSS** and **JS**: custom styles and small scripts, without any JavaScript framework.

### Tests

- **pytest**: tests to check that the Python functions work correctly. The database tests create a test user and course before each test and delete everything afterwards, so one test does not depend on another.

## Project structure / Files

```
Eutava/
├── .env.example               # Template of the .env file
├── .gitignore                 # Files that Git ignores 
├── requirements.txt           # List of packages required to run the project
├── README.md                  # Project documentation
├── backend/                    
│   ├── pytest.ini             # pytest configuration
│   ├── app/
│   │   ├── __init__.py        # File so that Python recognizes app as a package
│   │   ├── main.py            # Flask app creation, login, registration, account, home and error handling
│   │   ├── routes.py          # Course and attendance marking routes
│   │   ├── holidays.py        # Routes for managing holidays
│   │   ├── attendance.py      # Rules and calculation logic for absences and status
│   │   ├── models.py          # Functions with SQL queries to the database
│   │   ├── db.py              # Connection to PostgreSQL and table creation
│   │   ├── schema.sql         # Structure of the database tables
│   │   ├── security.py        # Argon2 password hashing and verification setup
│   │   └── decorators.py      # Decorator to block users who are not logged in
│   └── tests/
│       ├── conftest.py        # Fixtures and helpers shared between the tests
│       ├── test_attendance.py # Tests for the absence calculation and the status
│       ├── test_db.py         # Tests for the connection and table creation
│       ├── test_decorators.py # Tests for the login decorator
│       ├── test_holidays.py   # Tests for the holiday routes
│       ├── test_main.py       # Tests for login, registration, account and error handling
│       ├── test_models.py     # Tests for the SQL queries to the database
│       ├── test_routes.py     # Tests for the course and attendance routes
│       └── test_security.py   # Tests for password hashing and verification
└── frontend/
    ├── static/
    │   ├── css/style.css      # Content style settings
    │   └── js/script.js       # Behavior layer (switching between light and dark mode)
    └── templates/
        ├── base.html          # HTML skeleton with head, bootstrap and theme
        ├── layout.html        # Base for the logged-in pages, with sidebar and notices
        ├── components/
        │   ├── sidebar.html   # Navigation sidebar
        │   └── flash.html     # Notice messages (flash) module
        ├── login.html         # Login with email and password
        ├── register.html      # User registration template
        ├── index.html         # Home page with the day's classes
        ├── courses.html       # Courses page showing the user's courses
        ├── new_course.html    # Course creation
        ├── edit_course.html   # Template for editing the course data
        ├── course_detail.html # Details page of the course selected by the user
        ├── holidays.html      # Page of holidays registered by the user
        └── settings.html      # User account settings
```

### Folders
- **Project root**: Contains the configuration to run the project: the `requirements.txt` with the dependencies and the `.env.example`, a template of the `.env` where each person puts the database address and the secret key.
- **`backend/`**: All of the server's Python code. The `flask` and `pytest` commands are run from inside this folder.
- **`backend/app/`**: The core of the application. `main.py` creates the Flask app and registers the course (`routes.py`) and holiday (`holidays.py`) blueprints. Database access is kept separate from the logic: `models.py` and `db.py` only read from and write to PostgreSQL, while `attendance.py` only does the absence calculation, without depending on the database.
- **`backend/tests/`**: The unit tests with pytest, one file for each file in `app/`. `conftest.py` holds the data and functions used by several tests.
- **`frontend/`**: Everything the browser receives. Flask is configured in `main.py` to look for the templates and static files in this folder.
- **`frontend/static/`**: Files sent as they are, without going through Jinja: the custom CSS and the JavaScript.
- **`frontend/templates/`**: The HTML pages built by Jinja. `base.html` is the skeleton of all pages. `layout.html` inherits from it and adds the sidebar and the notices, and is used by all pages for logged-in users. The login and registration screens inherit directly from `base.html`, because they don't have a sidebar.
- **`frontend/templates/components/`**: Pieces of HTML reused across several pages with `include`: the sidebar and the notice messages.

### Main Files

**Backend**

- `__init__.py`: There is no code, but it must exist. File required for Python to recognize the directory as a package.

- `attendance.py`:
  - class Course: class definition for the courses 
  - holiday_desc( ): returns the holiday description if the day is a holiday
  - day_info( ): returns information about the day
  - course_stats( ): returns course statistics
  - holiday_classes( ): returns a list of days with cancelled classes
  - parse_month( ): converts text from the URL into year and month
  - format_month( ): inverse of parse_month
  - shift_month( ): moves the displayed month to the next or previous one
  - month_grid( ): builds the calendar of a month

- `db.py`:
  - load_dotenv( ): loads environment variables from .env into the operating system environment
  - get_connection( ): returns a connection to the database
  - init_db( ): initializes the database with the schema from schema.sql

- `decorators.py`:
  - login_required( ): decorator that redirects if not logged in

- `holidays.py`:
  - Blueprint( ): holidays get a separate blueprint because they are not tied to a course
  - list_holidays( ): lists holidays and shows the registration form
  - show_form_error( ): shows the holidays again with an error message
  - create_holiday( ): registers a holiday
  - remove_holiday( ): removes a holiday

- `main.py`:
  - load_dotenv( ): loads environment variables from .env into the operating system environment
  - Flask( ): initializes the Flask app
  - .register_blueprint( ): registers the course and holiday routes
  - CSRFProtect( ): requires a valid token on every POST/PUT/PATCH/DELETE
  - init_db_command( ): initializes the database with init_db()
  - handle_db_error( ): handler that re-renders the page when the database connection fails
  - handle_csrf_error( ): handler that goes back to the form when the token is invalid
  - home( ): loads the home page
  - login( ): login form on GET and submission on POST
  - register( ): GET shows the form and POST creates the user
  - change_password( ): validates and updates the user's password
  - settings( ): shows the current name and email and the account forms
  - change_name( ): validates and updates the user's name
  - change_email( ): validates and updates the user's email
  - delete_account( ): confirms with the password and deletes the user
  - logout( ): clears the session

- `models.py`:
  - user_exists( ): checks whether the user exists (for tests)
  - email_exists( ): checks whether the email is already registered (for tests)
  - create_user( ): creates a user
  - get_user( ): gets the user's id, name and password hash by email
  - get_user_hash( ): gets the hash by id 
  - update_user_hash( ): updates the user's hash by id
  - get_user_info( ): gets the name and email by id
  - update_user_name( ): updates the user's name by id
  - update_user_email( ): updates the user's email by id
  - delete_user( ): deletes the user by id
  - create_course( ): creates a course in the database
  - get_courses( ): lists the user's courses
  - get_course( ): lists the data of a course
  - get_schedule( ): lists the weekdays on which the course has classes
  - set_attendance( ): records/updates the attendance record on a day
  - get_attendances( ): fetches attendance by course_id
  - delete_attendance( ): deletes the attendance using course_id and date
  - add_holiday( ): creates and fills in a new holiday
  - get_holidays( ): fetches holidays by user id
  - delete_holiday( ): deletes a holiday by user id and holiday id
  - holiday_overlaps( ): checks whether the date is covered by a holiday
  - update_course( ): updates course data
  - delete_course( ): deletes a course by course id and user id
  - update_schedule( ): deletes the old schedule and inserts the new one
  - build_course( ): builds and returns an object with the course data

- `routes.py`:
  - Blueprint( ): blueprint definition for the course pages
  - list_courses( ): lists courses, with the status coming from course_stats
  - new_course( ): form to create a course
  - course_detail( ): course details, with a calendar that uses day_info for each day
  - edit_course( ): edits an existing course
  - remove_course( ): removes the course, and the attendance records go with it through DELETE CASCADE
  - back( ): helper function that defines where to go back to after saving attendance
  - mark_attendance( ): marks presence or absence on a day

- `security.py`:
  - PasswordHasher( ): class from the argon2 library with methods to generate and verify password hashes
  - hash_password( ): generates the hash for the password
  - verify_password( ): checks whether the password matches the hash

- `schema.sql`: SQL that defines the tables for creating the database


**Frontend**

- `base.html`: Base template from which the web application's pages start, responsible for the first template layer that defines the HTML structure, imports the bootstrap framework, the icons, the text font, the script that applies the previously saved theme, and provides blocks to be filled in by the other templates.

- `course_detail.html`: Shows the details of the selected course, with shortcuts to edit it and manage holidays. It shows:
  - the total number of absences compared to the limit set by the user, with a risk level indicator;
  - the weekdays with classes and the number of classes on each one;
  - the classes cancelled by registered holidays;
  - an interactive calendar to mark attendance and absences on past and future days;
  - the course's attendance record history.

- `courses.html`: Shows in cards the courses registered by the user, briefly displaying the risk level, the number of absences used and left, and the weekdays with classes. Each card leads to the course details. If there are no registered courses, it shows a button inviting the user to register one.

- `edit_course.html`: Form filled in with the course's current data, where the user can change the name, the start and end dates, the weekdays with the number of classes, the absence limit and how unlogged days count (present or absent). It also allows deleting the course, with a confirmation first, since the attendance records are deleted along with it.

- `holidays.html`: Brings together, in different sections, the registration and the list of the user's holidays, which apply to all courses. The user enters the description, the start date and, optionally, the end date in case of a holiday period or break.  It is not possible to register holidays on days that already have another one. 

- `index.html`: The home page with the date, a greeting to the user and the day's classes, where they can mark present, absent, partial absence when there is more than one class, or that there was no class, as well as undo whenever they want. Next to it, a summary of all courses showing the risk level and the absences left.

- `layout.html`: Second template layer, which extends base.html and defines the structure of the app's internal pages, such as the navigation sidebar, the flask notice messages area and the main_content block, filled in by each page in its template.

- `login.html`: Entry screen of the application that extends base.html directly, with an email and password form. It shows notice messages, such as unfilled fields, and offers a link to create an account in case the user doesn't have one.

- `register.html`: Account creation screen, which extends base.html directly, with a form for full name, email and password with a minimum of 8 characters. It shows notice messages, such as unfilled fields, invalid or already registered email and when the password is too short, keeps the typed name and email in case of an error, and offers a link for those who already have an account.

- `new_course.html`: Course registration form, where the user enters the name, the start and end dates, the weekdays with the number of classes, the absence limit and how unlogged days count. The class count fields appear only for the selected weekdays.

- `settings.html`: Account settings page, where the user sees an avatar with their initials and can change their name, email and password in separate forms. Changing the email and changing the password require the current password. It also allows deleting the account, with a password confirmation.

- `sidebar.html`: Sidebar component for navigating the internal pages, included by layout.html, with the logo, the navigation menu and, at the bottom, a button to add a course. In the footer are the theme button, where you can switch between light and dark, the user's name and initials, and the logout button. On mobile screens, it becomes a bar at the top of the page.

- `flash.html`: Component that shows the application's notice messages, such as errors, confirmations and information, with the color of each alert defined by the message category. It is included by layout, login and register.html.

- `style.css`: The app's own styling file, which complements bootstrap by defining the project's colors and the dark theme, the look of the sidebar, cards, lists, calendar, forms and confirmation windows, as well as the adaptation for small mobile screens, where the sidebar moves to the top of the page.

- `script.js`: Script that controls the app's light/dark theme. When the sidebar button is clicked, it switches the theme, saves the choice in the browser's localStorage and updates the icon and text on the button. Applying the saved theme when the page loads is done in base.html.

## Design decisions

### Why Python?
We chose Python because it is a simpler and more practical language for building projects; other languages we have experience with would be more complicated for achieving our goals.
- Enzo - "Since I have been familiar with the Python language for a long time and it was covered in CS50, I thought it would be ideal for this project"

### Python + Flask + Jinja: CS50 content
We chose this combination because we learned and practiced it in the CS50 course. We have already used this combination in other projects after learning it in CS50, so we decided to stick with what we learned in the course.

### Bootstrap to help with styling

We had already used it before in other projects and decided to use it in this one to make the process easier without having to create components from scratch, and to make the styling more visually pleasing with ready-made components

- Augusto - "Bootstrap helped me build the screens with a more consistent look that adapts to phones, without creating each component from scratch. I complemented it with style.css to adjust some details that were part of the project's identity."

### Why PostgreSQL and not SQLite3?
We started the project planning to use SQLite3 because we learned it in CS50, but we decided to switch to Postgres.

- Augusto - "SQLite allows only one write at a time across the whole database, so with several users saving at the same time, the writes get queued and can fail. For the current size it would be enough, but thinking about putting the project into production, PostgreSQL handles simultaneous writes better." 

We had already run into this same problem while working on another project; in that other project we solved it with aiosqlite, but now we chose to use PostgreSQL, which we learned during college.

### Why does a holiday affect all courses?
Initially we planned to register each holiday tied to a course, but later we decided to change it so that a holiday affects all of the user's courses. This is because, although a half-day break could affect one course and not another on the same day, it is a rare case that, for the scope of our project, isn't worth maintaining a relationship table between courses and holidays. This decision may be reconsidered if the project goes into production with real customers 

### Blueprint for courses
We chose to use a Blueprint to organize the routes related to courses, separating them from the authentication and user account routes.

### Separate blueprints for holidays
When we changed the plan to holidays tied to the user, we created a blueprint dedicated to holidays because they are not tied directly to each course but to the user

### Overlapping holidays
It was decided that each day would have at most one holiday description; to achieve this, we organized the code so that, before saving, it checks whether the new range overlaps any already registered holiday.

### Changing the calendar month through the URL
The user may want to adjust earlier days of the course that were marked incorrectly; for this, we chose to use < > arrows as simple links to change the displayed month through the `?m=YYYY-MM` parameter in the URL.

### Settings page
To avoid creating several settings pages for each piece of account information, the account forms are all on a single page; that is why the routes for each action only accept POST, and the GET is the settings route.
If one of the forms has an error, the website reloads the settings page with the error message. We chose this so that the browser doesn't resubmit the form with the passwords if F5 is pressed.

### Security when changing the email
We decided to require the user to type the account password when changing the email so there is no risk of someone else accessing the logged-in browser and changing the account's email without permission 

### Timing conflicts between checking used emails and changing the database
To avoid the problem of a user creating an account with the same email between the existing-account check and another user's account creation, we chose to use UNIQUE in the database to ensure that the same email is not registered for different users.

### Name is stored in the session
The user's name is saved in the session and the home page shows this value. When the name is changed, we decided the session should be updated along with it, so the new name appears without needing to log in again.

### Handlers are not used for all pages
There are pages with forms that must come already filled in. To avoid losing the information when rendering through the generic handler, which can't pass data, we decided that the handler only opens pages that don't need to be built with pre-filled information.

### python-dotenv for environment variables
A problem we often run into when programming as a team using public repositories is keeping environment variables working and secure without other people having to change their system's environment directly when testing. So we chose to use the dotenv library so that the user only needs to type the environment variable data into their .env, and load_dotenv does the rest of the work by loading it into the operating system.

### Connecting the database with psycopg
During college, in the Database course, we learned to use PostgreSQL with DBeaver. For this project, we researched how to connect the database directly to Python and chose to use the psycopg library.

### Hashing passwords with argon2
While researching methods to encrypt passwords in Python, we were choosing between bcrypt and Argon2id. We chose Argon2 because it was more recommended by the source used as the basis for our research. (site in the references at the end of the documentation)

### Increasing security with Flask-WTF
Seeing the security gap against requests coming from other sites, and thinking about putting the website into production in the future, we chose to use Flask-WTF to implement the CSRF token, including it in all forms. This way, the server checks the token on each request to ensure the request came from the website itself and not from an external site.

### Checking with email-validator
To ensure that, when registering an account on the website, the user doesn't type something else in place of the email, we used the email-validator library to validate it without having to build an email format verification system from scratch.

### Switching from .email to .normalized
The library's authors warned that .email is deprecated and will be removed in a future version. That is why we changed .email to .normalized wherever it was used, which returns the same value.

### Unit tests with pytest
We used pytest to create the unit tests for the project. The TDD approach of writing tests before the code was not followed, but we wrote the tests to ensure that everything keeps working correctly as the project grows.

### Tests with the real database
We chose to use the same database as the website for the tests. The tests do not interfere with what is already in the database; they only create, change and delete test users. To avoid errors, we turn off the CSRF token during the tests and turn it back on when they finish. The database and CSRF error notices were tested manually by turning off the database.

### Default presence
The biggest problem with recording your attendance in a spreadsheet is forgetting to mark whether or not you attended on a given day. That is why in the project we decided to have a preset that automatically marks present or absent according to the user's preference.

### Absences counted per class, not per day
Initially we were going to build the project to mark absences per day, but we realized that would be flawed, so we marked them by the number of classes on the day, since depending on the college there are days with different numbers of classes per course, and the student may also attend one class and decide to miss another. 

### Today does not count as an absence
If the user does not mark whether they attended on the day, the day stays pending and only changes to the default marking on the next day, so that the day isn't already recorded as present or absent by the automatic filling before the class even happens

### A holiday takes priority over the record
There was a conflict of marking an absence on a holiday when the holiday was registered after marking it as an absence. To solve this, we chose to have the holiday cancel any record on that day, since absences should not be recorded on a holiday.

### Absences calculated on the fly
The total number of absences is not saved in the database but is calculated every time the page opens, so that the number stays correct when the student changes the schedule, registers a holiday or changes the default presence.

### Calculation separate from the database
attendance.py only does calculations and does not access the database. We chose this to keep the code more organized and to allow testing the absence calculation without needing PostgreSQL running.

### Hand-written SQL
We wrote the queries directly in SQL, as we learned in CS50 and in the Database course, without using an ORM.

### Rules in the database and in Python
Important rules such as "absences cannot exceed the number of classes" are checked twice. Python checks them to show the message to the user, and the database checks them again to ensure no wrong data is saved.

### One record per day
To avoid a conflict of two records on the same day, if you try to save a record again, only the existing one is updated.

### Difference between "No class" and "Undo"
"No class" is saved as a day with 0 classes, so the day doesn't count. While "Undo" deletes the record from the database and the day goes back to following the default presence.

### Editing the weekly schedule
To avoid having to compare day by day what changed when editing the schedule, we chose to simply replace the old one with the new one when editing.

### Each user only accesses their own data
For security, every database query filters by the logged-in user. If someone tries to open another person's course by changing the number in the URL, the website only responds "Course not found".

### Generic error message on login
When login fails, we chose to show "Invalid email or password" without saying whether the error was in the email or the password. 

### Email always in lowercase
The email is saved in lowercase on registration and when changing the email. So typing an email in CAPS gives the same result as all lowercase.

### The email is not checked on the internet
email-validator can query the internet to see whether the email's domain exists. We chose not to implement this for now because, without internet (testing locally) or if the query fails (a third-party problem, not our project's), a valid email would be rejected on registration.

### Going back to the same calendar month
When the student saves a day through the calendar, the website goes back to the same month they were viewing, so they aren't redirected to the beginning every time they change the record.

### Marking "No class" before the day
Future days can be clicked on the calendar to mark "No class" in advance, considering days when professors announce that there will be no class.

### Year limit on the calendar
The month in the URL only accepts years between 1900 and 2100, because very distant years broke the calendar during the tests. We know this range back to 1900 isn't needed; we just left it because it is within what the system supports.

### Known limitations
Points we accepted for the size of this project, but that would change if the website goes into production:
- **Holidays on the same day**: only Python has a layer of protection against saving holidays on the same day, the database does not. In an unlikely case, two holidays could be registered at the same time on the same day, which should not impact how it works.
- **Today's date**: "today" comes from the server's clock. If the server is in a different time zone, the day may change at a different time than for the student. We chose to keep it this way because even if the server's day changes before the user's device, the user can still change the automatically made record.
- **Changes to the tables**: the `init-db` command only creates tables that don't exist yet; if a table changes, the database needs to be recreated. We left it this way because we don't plan to change the database tables.

## How to run

### Prerequisites

- **Python 3**
- **PostgreSQL**
- **Git**

If you don't have PostgreSQL installed **[click here](https://www.youtube.com/watch?v=uDQYga8Pw28)**  
If you don't have Git installed **[click here](https://www.youtube.com/watch?v=dyK0v3RiSm8)**

`! [For the following commands, use PowerShell if you are on Windows, or the terminal on macOS / Linux]`

### 1. Clone the repository from GitHub

```bash
git clone https://github.com/EnzoHashinokutiXavier/Eutava.git
cd Eutava
```

This will make a copy of the GitHub repository in a folder called Eutava wherever you have the terminal open. If you want to save the repository in a specific folder, navigate the folder path by typing cd + the folder name before pasting the command.

### 2. Create and activate the virtual environment

If you are on Windows, paste the following command into PowerShell, still in the project root:

```bash
python -m venv venv
venv\Scripts\Activate.ps1
```

If you are on a macOS or Linux device, use in the terminal:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install the dependencies

The next command will install the libraries needed for the project to work:

```bash
pip install -r requirements.txt
```

### 4. Create the database

Connect to PostgreSQL and create an empty database:

```bash
psql -U postgres -c "CREATE DATABASE eutava;"
```

### 5. Create the .env file

Copy `.env.example` to a new file called `.env` in the project root:

Windows:

```bash
copy .env.example .env
```

macOS / Linux:

```bash
cp .env.example .env
```

Then open the .env and fill in the two values:

```bash
DATABASE_URL=postgresql://postgres:YOUR_POSTGRES_PASSWORD@localhost:5432/eutava
SECRET_KEY=paste_a_random_string_here
```

- In `DATABASE_URL`, replace: 
  - `YOUR_POSTGRES_PASSWORD` with your PostgreSQL password.
  - `postgres` with your user, if it is a different one.
- `SECRET_KEY`: type any long, random string.

### 6. Create the tables

Go into the backend folder:

```bash
cd backend
```
All flask commands must be run from inside the backend folder.

```bash
flask --app app.main init-db
```

### 7. Start the server

```bash
flask --app app.main run
```

Open http://127.0.0.1:5000 in your browser.

### Common problems

Problems we had during development

- Could not import 'app.main': you are not inside the backend folder, run 
  ```bash
  cd backend
  ```
- Connection refused / Connection timed out: the PostgreSQL service is not running, or the port is not 5432. 
- Password authentication failed: wrong user or password in DATABASE_URL. 
- 'flask' is not recognized: the virtual environment is not active. See step 2. 
- 'psql' is not recognized: PostgreSQL's bin folder is not in your PATH (common on Windows). Create the database with pgAdmin instead, or run psql using its full path.

## Testing 

`! [Before running the tests, follow steps 1 to 6 of "How to run"]`

- The tests must be run in the `backend` folder.
- The tests do not delete your data in the database; they create users and data that are deleted at the end of the tests.

### How to test

If you are not in the backend folder, paste into the terminal: 
```bash
cd backend
```

To run the tests, paste:
```bash
pytest
```

## AI usage

We used AI as support to answer questions, review the code and look for flaws. The snippets where it helped are marked in the code with the comment `AI usage` in the backend and `AI-assisted` in the frontend.  
AIs used: Claude (VS Code extension) for analyses and recommendations; VS Code's commit message generator (GitHub Copilot).

`! [Note: The comments, variable names, and documentation were originally written in Portuguese and later translated into English with the help of AI. As a result, some translations may contain errors or slight changes in meaning.]`

### Security

- **CSRF**: in a security check during the project planning, the AI warned that a malicious site could make requests on behalf of the logged-in user. That is why we use the Flask-WTF CSRF token in all forms.
- **Global error handlers**: when we asked the AI for recommendations on how to handle errors correctly, it recommended handling database connection errors and CSRF errors in a single place, improving code organization and avoiding unnecessary repetition.
- **Email validation**: when we were looking for a way to verify that the text typed into the email field actually had an email format, the AI recommended using a Python library, which checks the format but does not check whether it is a real or active email address.
- **Clearing the session on login**: the AI recommended clearing the session before logging in, to protect against the "session fixation" attack.
- **Logging database errors**: the AI suggested the line that saves the details of a database error in the server log, without showing those details to the user.

### Logic review and bug fixes

- **Order of validations on registration**: while checking whether we were following correct logic in the code, the AI noticed that checking the empty fields after validating the email would show the wrong error message.
- **User that no longer exists**: the AI identified a possible problem when the session points to a user that has already been deleted; the problem has already been solved.
- **Database functions**: the AI pointed out functions needed for the development of our project that had not been written yet, also found logic flaws and suggested improvements to the logic of the functions already written.
- **Routes**: the AI found an inconsistency that has already been fixed.
- **Account routes**: the AI's code analysis identified problems that led to the decisions about the Settings routes. 
- **Calendar month validation**: when we asked how to check that the user didn't try to cause an error by intentionally changing the URL, the AI recommended creating a date "date(year, month, 1)" to test whether the month coming from the URL is valid.
- **Marking the same day again**: the AI pointed out SQL's `ON CONFLICT` command to update the existing record instead of creating another one.

### Code organization

- **login_required decorator**: when we asked for a code analysis, the AI recommended a decorator to unify the logic in a single place to avoid unnecessary code repetition. It also suggested using `@wraps`, to keep the routes' original names and avoid conflicts in url_for.
- **Form dates**: the AI suggested `date.fromisoformat` to convert the form's dates into date objects.
- **Building dictionaries**: two snippets were adapted from examples given by the AI, namely the weekly schedule in routes.py and the attendance dictionary in models.py.
- **Course lists and dictionaries**: the AI recommended `default_factory` so that each course has its own lists and dictionaries, without sharing them with other courses.
- **Sorting the courses**: the use of `lambda` to sort the courses by absences left was adapted from an AI example.
- **Holiday form errors**: the AI suggested creating the `show_form_error` function to avoid repeating the same code for each error message.

### Frontend

- Augusto - "I turned to AI to refresh concepts, answer implementation questions and help with the logic of some snippets, adapting the answers to our project."

- **Course edit form**: we asked the AI how to make the class days come already filled in when the page opens.
- **Course details**: the AI helped plan how to sort the displayed attendance history.
- **Calendar modal**: when we had questions about how to implement our idea, the AI helped with the logic of the modal that opens when clicking on a day.
- **Settings**: the AI helped with the logic of getting the initials of the name for the avatar and with the structure of the Bootstrap modal that confirms account deletion.

### Tests

- Enzo - "My biggest use of AI was in planning and developing the tests, since I'm not that familiar with them and needed the tests to be done correctly so they wouldn't give wrong results and false positives that would make us believe the code is still working correctly when there may be a flaw in the project's code and in the tests' verification logic. For some tests I had to ask the AI to show me how to do it and I adapted it to my own way"

- **Planning**: I used AI to help me choose the cases I would test for the functions
- **Test structure**: I asked the AI for analyses and recommendations to follow good practices in organizing the tests.
- **Unit tests**: I used AI to learn how to write unit tests and organize them better.
- **Review**: when I finished the tests, I asked for reviews of what was right and what needed to be changed before making a commit.
- **Review of unnecessary tests**: we asked the AI to analyze the test files to find repeated or useless tests.
- **Shared test data**: while investigating a failing test, the AI recommended defining the data at the beginning of the file. This way, all tests use the same values. Later, with conftest.py, this data was moved there, shared by all test files.
- **Creating conftest**: the AI recommended creating conftest.py to gather the fixtures and helpers used in several test files
- **Import conflict**: the tests wouldn't run because the app import conflicted with the app folder. The AI showed how to rename the import
- **Duplicate constants**: the AI identified that the constants in test_models.py were leftovers from creating conftest.py and that, if an email changed in only one file, the database cleanup would leave test users behind.
- **Table test**: the AI suggested using `information_schema.tables` to check whether the tables were created.
- **Test that passed by coincidence**: the AI noticed that an email test in test_main.py only passed because the constant's value was equal to the expected text. If the constant changes, the test breaks.
- **Data leaking between tests**: the AI suggested creating the dictionary inside the test function, so that one test doesn't change another's data.

### Commit messages

- **Commit generator**: Most of the commit messages were generated by VS Code's commit message generator (GitHub Copilot), based on the changes in each commit. 
- Enzo - "There were commits where I asked the AI for examples of commit messages for what I had done and chose the one that seemed to best explain it to whoever reads the commit history".
- **Compliance**: Although the commit messages were generated by AI, we focused on keeping the essence of our work in the content of the changes made in each commit, seeking to follow CS50's rules on AI usage.

### Documentation

- **Reviews**: AI was used to review the readme content, identifying errors and missing parts and giving suggestions for changes and ideas of what to add to the documentation.
- **Placeholder texts**: There were AI-generated texts temporarily pasted in to structure the documentation, which have already been replaced by original content.
- **Translation**: The developers' native language is Brazilian Portuguese. Although we know English, we chose to use AI to translate the documentation and comments into English, in order to avoid translation errors.

## References

Flask + Jinja:   
https://www.youtube.com/watch?v=gnkkLc8IAMI  
Flask sessions:  
https://www.youtube.com/watch?v=iIhAfX4iek0&list=PLzMcBGfZo4-n4vJJybUVV3Un_NFS5EOgX&index=5  
Responsive navbar Bootstrap5:  
https://www.youtube.com/watch?v=h5apE3E72wY&list=PLj0z0WBaTiH7jOjO7C0w2lSeuuisoiSR9  
Pytest:  
https://www.youtube.com/watch?v=EgpLj86ZHFQ  
Email validator:  
https://pypi.org/project/email-validator/  
Markdown:  
https://docs.github.com/pt/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax  
BCrypt vs Argon2id vs SHA-256:  
https://toolboxdevdesign.com.br/artigos/bcrypt-argon2-sha256-comparativo
