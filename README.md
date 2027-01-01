# Meal and Calorie Tracker
Name: Trim Emini

Student code: 1013254
## Demo Video
[Watch the demo](https://youtu.be/68xo3BTQX4o)

## About
A Flask app to add, view, edit and delete meals and see total calories per day.
Data is stored in SQLite (`meals.db`).

## Who it is for
It is for people who want to keep track of their calories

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

## Files
- app.py: It handles register,login and logout and saves data in meals.db. Users can count their calories and delete,add and edit meals
- helpers.py: functions that check the registration form, send visitors who aren't logged in to the login page, tell the number of calories left and sort meals by calories from the highest to the fewest.
- schema.sql: creates three tables. users saves username, password hash and goal. foods saves the user, food name and calories. meals saves the user, the food, the meal type and the day.
- templates/: layout.html has the navigation bar and is used by the other pages, index.html is for calories and goals, login.html is for login info and register.html is for registration.
- static/styles.css: is for the styling of the page, like size, color and hovering.
- requirements.txt: lists Flask version 3.0 or newer and is installed with pip install -r requirements.txt.

## Design decisions

### Database
I made three tables: users, foods and meals. Each meal is connected to a user and a food, to tell which person ate what.

### Algorithm
I used selection sort to sort meals from the highest to the lowest calories.
