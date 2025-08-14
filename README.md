
# Student Performance Tracker

A simple Flask web app to add students, record subject-wise grades, view student details, compute averages, and see reports (subject-wise toppers and class averages).

## Features
- Add students with **name** and **roll number** (uniqueness enforced).
- Add grades (0–100) per subject for each student.
- View per-student details + average.
- **Reports** page with subject-wise **topper** and **class average**.
- Uses **SQLite** via Flask-SQLAlchemy for persistence.
- Ready for one-click deploy to **Heroku** (or any WSGI host).

## Project Structure
```
student_tracker/
 ├── app.py
 ├── templates/
 │   ├── layout.html
 │   ├── index.html
 │   ├── student.html
 │   └── reports.html
 ├── static/
 │   └── style.css
 ├── requirements.txt
 ├── Procfile
 └── README.md
```

## Local Setup

1. **Create and activate a virtual environment**
   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # macOS/Linux
   source .venv/bin/activate
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the app**
   ```bash
   flask --app app run
   ```
   - Open http://127.0.0.1:5000 in your browser.

> The SQLite database (`students.db`) is created automatically on first run.

## Heroku Deployment (Quick Start)

1. **Login & create app**
   ```bash
   heroku login
   heroku create your-app-name
   ```

2. **Push code**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   heroku git:remote -a your-app-name
   git push heroku main
   # If your default branch is master:
   git push heroku master
   ```

3. **Set a secret key (recommended)**
   ```bash
   heroku config:set SECRET_KEY=$(python -c "import secrets; print(secrets.token_hex(16))")
   ```

4. **Open the app**
   ```bash
   heroku open
   ```

## Usage Tips
- Add a few students from the Home page.
- Click a student's name to open their page and add grades.
- Visit the **Reports** page to view subject toppers and class averages.
- Scores must be integers in [0, 100].

## Optional Enhancements
- Edit/update grades.
- Export CSV report for a class/subject.
- Authentication for teacher logins.
- Subject list normalization (dropdown instead of free text).
- Pagination and search.


## New Enhancements
- **Authentication** (Flask-Login): default admin user `admin` / `admin` (change via `ADMIN_PASSWORD` env var).
- **Protected actions**: adding/editing/deleting students or grades requires login.
- **Edit grades** inline on the student page.
- **Export CSV** of all grades at `/export/grades.csv`.
- **Subject dropdowns** with predefined subjects.
- **Search** students by name/roll with **pagination** (10 per page).

