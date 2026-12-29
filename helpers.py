from functools import wraps

from flask import redirect, session


def check_registration(username, password, confirmation):
    """Return an error message, or None if the form is valid."""
    if not username:
        return "Enter a username."
    if not password:
        return "Enter a password."
    if password != confirmation:
        return "Passwords do not match."
    return None


def login_required(f):
    """Send visitors who are not logged in to the login page."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect("/login")
        return f(*args, **kwargs)
    return decorated


def calories_left(goal, total):
    """Return how many calories remain today (negative if over the goal)."""
    return goal - total