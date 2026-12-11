from functools import wraps
from flask import session, flash, redirect, url_for


# Decorator for routes that require login; if not logged in, redirects to the login page
def login_required(view):
    @wraps(view) # keeps the original function name. Otherwise the protected routes end up with the name wrapped_view, causing a conflict in Flask and breaking url_for
    def wrapped_view(*args, **kwargs): # wraps the original view and receives the same arguments as it
        if "user_id" not in session: 
            flash("You're not logged in!", "info")
            return redirect(url_for("login"))
        return view(*args, **kwargs) # calls the original view with the same arguments
    return wrapped_view # returns the function that wraps the original view, which will be called in its place


# AI usage: initially we had implemented in each function a logic to check whether the user was logged in, but this caused a lot of code repetition. When we asked the AI how to solve this problem, it recommended using a decorator. We centralized in this file the logic that applies to all routes that require login. The AI also suggested using @wraps to avoid conflicts in Flask