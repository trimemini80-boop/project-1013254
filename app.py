import sqlite3
from datetime import date

from flask import Flask, abort, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash
from helpers import calories_left, check_registration, login_required, sort_by_calories

app = Flask(__name__)
app.config["SECRET_KEY"] = "dev-key-for-school-project"
app.config["DATABASE"] = "meals.db"

MEAL_TYPES = ["Breakfast", "Lunch", "Dinner", "Snack"]


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(error):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    with app.app_context():
        with open("schema.sql") as file:
            get_db().executescript(file.read())
        get_db().commit()

init_db()


def read_form():
    """Return (values, error) for the meal form."""
    name = request.form.get("name", "").strip()
    meal_type = request.form.get("meal_type", "")
    calories = request.form.get("calories", "")
    day = request.form.get("day", "")

    if not name:
        return None, "Enter a meal name."
    if meal_type not in MEAL_TYPES:
        return None, "Choose a meal type."
    try:
        calories = int(calories)
        date.fromisoformat(day)
    except ValueError:
        return None, "Enter whole-number calories and a valid date."
    if not 0 <= calories <= 10000:
        return None, "Calories must be between 0 and 10000."
    return (name, meal_type, calories, day), None


def get_meal(meal_id):
    """Return one of the logged-in user's meals, or show a 404 page."""
    meal = get_db().execute(
        "SELECT meals.id, meals.meal_type, meals.day, foods.name, foods.calories "
        "FROM meals JOIN foods ON meals.food_id = foods.id "
        "WHERE meals.id = ? AND meals.user_id = ?",
        (meal_id, session["user_id"]),
    ).fetchone()
    if meal is None:
        abort(404)
    return meal


def get_food_id(name, calories):
    """Find this user's food, or create it, and return its id."""
    db = get_db()
    food = db.execute(
        "SELECT id FROM foods WHERE user_id = ? AND name = ? AND calories = ?",
        (session["user_id"], name, calories),
    ).fetchone()
    if food:
        return food["id"]
    cursor = db.execute(
        "INSERT INTO foods (user_id, name, calories) VALUES (?, ?, ?)",
        (session["user_id"], name, calories),
    )
    return cursor.lastrowid


@app.route("/")
@login_required
def index():
    day = request.args.get("day") or date.today().isoformat()
    db = get_db()
    meals = db.execute(
        "SELECT meals.id, meals.meal_type, meals.day, foods.name, foods.calories "
        "FROM meals JOIN foods ON meals.food_id = foods.id "
        "WHERE meals.user_id = ? AND meals.day = ? ORDER BY meals.id",
        (session["user_id"], day),
    ).fetchall()
    total = db.execute(
        "SELECT COALESCE(SUM(foods.calories), 0) AS total "
        "FROM meals JOIN foods ON meals.food_id = foods.id "
        "WHERE meals.user_id = ? AND meals.day = ?",
        (session["user_id"], day),
    ).fetchone()["total"]
    goal = db.execute(
        "SELECT goal FROM users WHERE id = ?", (session["user_id"],)
    ).fetchone()["goal"]
    return render_template(
        "index.html", meals=sort_by_calories(meals), total=total, day=day, types=MEAL_TYPES, meal=None,
        goal=goal, left=calories_left(goal, total)
    )


@app.route("/goal", methods=["POST"])
@login_required
def set_goal():
    try:
        goal = int(request.form.get("goal", ""))
    except ValueError:
        goal = 0
    if not 1 <= goal <= 10000:
        flash("Enter a goal between 1 and 10000.")
        return redirect(url_for("index"))
    db = get_db()
    db.execute("UPDATE users SET goal = ? WHERE id = ?", (goal, session["user_id"]))
    db.commit()
    flash("Goal updated.")
    return redirect(url_for("index"))


@app.route("/add", methods=["POST"])
@login_required
def add():
    values, error = read_form()
    if error:
        flash(error)
        return redirect(url_for("index"))
    name, meal_type, calories, day = values
    db = get_db()
    db.execute(
        "INSERT INTO meals (user_id, food_id, meal_type, day) VALUES (?, ?, ?, ?)",
        (session["user_id"], get_food_id(name, calories), meal_type, day),
    )
    db.commit()
    flash("Meal added.")
    return redirect(url_for("index", day=day))


@app.route("/edit/<int:meal_id>", methods=["GET", "POST"])
@login_required
def edit(meal_id):
    meal = get_meal(meal_id)
    if request.method == "POST":
        values, error = read_form()
        if error:
            flash(error)
            return redirect(url_for("edit", meal_id=meal_id))
        name, meal_type, calories, day = values
        db = get_db()
        db.execute(
            "UPDATE meals SET food_id = ?, meal_type = ?, day = ? "
            "WHERE id = ? AND user_id = ?",
            (get_food_id(name, calories), meal_type, day, meal_id, session["user_id"]),
        )
        db.commit()
        flash("Meal updated.")
        return redirect(url_for("index", day=day))
    return render_template("index.html", meal=meal, day=meal["day"], types=MEAL_TYPES)


@app.route("/delete/<int:meal_id>", methods=["POST"])
@login_required
def delete(meal_id):
    meal = get_meal(meal_id)
    db = get_db()
    db.execute(
        "DELETE FROM meals WHERE id = ? AND user_id = ?", (meal_id, session["user_id"])
    )
    db.commit()
    flash("Meal deleted.")
    return redirect(url_for("index", day=meal["day"]))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirmation = request.form.get("confirmation", "")

        error = check_registration(username, password, confirmation)
        if error:
            flash(error)
            return redirect(url_for("register"))

        try:
            db = get_db()
            db.execute(
                "INSERT INTO users (username, hash) VALUES (?, ?)",
                (username, generate_password_hash(password)),
            )
            db.commit()
        except sqlite3.IntegrityError:
            flash("That username is taken.")
            return redirect(url_for("register"))

        flash("Account created.")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        session.clear()
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = get_db().execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()

        if user is None or not check_password_hash(user["hash"], password):
            flash("Invalid username or password.")
            return redirect(url_for("login"))

        session["user_id"] = user["id"]
        return redirect("/")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


init_db()

if __name__ == "__main__":
    app.run(debug=True)