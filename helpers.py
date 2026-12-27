from functools import wraps
from flask import redirect, session, url_for


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


def check_registration(username, password, confirmation):
    if not username:
        return "Enter a username."
    if len(password) < 8:
        return "Password must be at least 8 characters."
    if password != confirmation:
        return "Passwords do not match."
    return None


def check_goal(goal):

    if not goal.isdigit():

        return "Error: Goal must be a whole number."

    goal = int(goal)

    if goal < 1 or goal > 10000:

        return "Error: Goal must be between 1 and 10000."

    return None