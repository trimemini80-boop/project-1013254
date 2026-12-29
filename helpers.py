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


def sort_by_calories(meals):
    """Selection sort: return the meals from most to fewest calories."""
    ranked = list(meals)
    for i in range(len(ranked)):
        # Find the biggest meal in the part that is not sorted yet
        biggest = i
        for j in range(i + 1, len(ranked)):
            if ranked[j]["calories"] > ranked[biggest]["calories"]:
                biggest = j
        # Swap it into position i
        ranked[i], ranked[biggest] = ranked[biggest], ranked[i]
    return ranked