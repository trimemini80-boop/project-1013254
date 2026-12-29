# Meal and Calorie Tracker

A Flask app to add, view, edit and delete meals and see total calories per day.
Data is stored in SQLite (`meals.db`).

## Run
1. `python -m pip install -r requirements.txt`
2. First time only: `python -c "from app import init_db; init_db()"`
3. `python -m flask run`
4. Open http://127.0.0.1:5000

## Features
- Register, log in and log out
- Daily calorie goal
- Sort meals by calories using my own selection sort
- Live meal search (JavaScript)
- Success messages after adding, editing and deleting
- Confirmation before deleting a meal
- Meal names limited to 50 characters