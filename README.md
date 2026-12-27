# Meal and Calorie Tracker

A Flask app to add, view, edit and delete meals and see total calories per day.
Data is stored in SQLite (`meals.db`, created automatically).

## Run
    py -m pip install -r requirements.txt
    py app.py

Then open http://127.0.0.1:5000

## Features
- Success messages after adding,editing and deleting
- Confirmation before deleting a meal
- Meal names limited to 50 characters