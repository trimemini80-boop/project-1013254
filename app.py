import sqlite3
from datetime import date

from flask import Flask, abort, flash, g, redirect, render_template, request, url_for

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
        get_db().execute(
            """CREATE TABLE IF NOT EXISTS meals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                meal_type TEXT NOT NULL,
                calories INTEGER NOT NULL,
                day TEXT NOT NULL
            )"""
        )
        get_db().commit()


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
    meal = get_db().execute("SELECT * FROM meals WHERE id = ?", (meal_id,)).fetchone()
    if meal is None:
        abort(404)
    return meal


@app.route("/")
def index():
    day = request.args.get("day") or date.today().isoformat()
    meals = get_db().execute(
        "SELECT * FROM meals WHERE day = ? ORDER BY id", (day,)
    ).fetchall()
    total = sum(meal["calories"] for meal in meals)
    return render_template(
        "index.html", meals=meals, total=total, day=day, types=MEAL_TYPES, meal=None
    )


@app.route("/add", methods=["POST"])
def add():
    values, error = read_form()
    if error:
        flash(error)
        return redirect(url_for("index"))
    db = get_db()
    db.execute(
        "INSERT INTO meals (name, meal_type, calories, day) VALUES (?, ?, ?, ?)", values
    )
    db.commit()
    flash("Meal added.")
    return redirect(url_for("index", day=values[3]))


@app.route("/edit/<int:meal_id>", methods=["GET", "POST"])
def edit(meal_id):
    meal = get_meal(meal_id)
    if request.method == "POST":
        values, error = read_form()
        if error:
            flash(error)
            return redirect(url_for("edit", meal_id=meal_id))
        db = get_db()
        db.execute(
            "UPDATE meals SET name = ?, meal_type = ?, calories = ?, day = ? WHERE id = ?",
            (*values, meal_id),
        )
        db.commit()
        flash("Meal updated.")
        return redirect(url_for("index", day=values[3]))
    return render_template("index.html", meal=meal, day=meal["day"], types=MEAL_TYPES)


@app.route("/delete/<int:meal_id>", methods=["POST"])
def delete(meal_id):
    meal = get_meal(meal_id)
    db = get_db()
    db.execute("DELETE FROM meals WHERE id = ?", (meal_id,))
    db.commit()
    flash ("Meal deleted.")
    return redirect(url_for("index", day=meal["day"]))


init_db()

if __name__ == "__main__":
    app.run(debug=True)
