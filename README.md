
# Student Performance Tracker — Flask

A minimal Flask web app to add students, set up courses, assign grades, and view reports (GPA per student and average points per course).

## Quick Start (Local)

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\activate
# macOS/Linux
# source .venv/bin/activate

pip install -r requirements.txt
flask --app app.py init-db
flask --app app.py run
```

App runs at http://127.0.0.1:5000

## Deployment (Render / Any PaaS)
- Ensure `Procfile` contains: `web: gunicorn app:app`
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app`
- (Optional) Set `SECRET_KEY` environment variable.

## How to Use

1. **Add Students**  
   Go to **Students** → fill **Full Name**, **Roll** (required), **Class/Section**, **Email** → **Add Student**.  
   Example: *Name:* Riya Sen, *Roll:* CSE-2025-034, *Class:* CSE 6th Sem, *Email:* riya@example.com.

2. **Add Courses**  
   Go to **Courses** → set **Course Code**, **Course Name**, **Credits** → **Add Course**.  
   Example: *Code:* CS601, *Name:* Machine Learning, *Credits:* 4.

3. **Assign Grades**  
   Go to **Grades** → choose a **Student** and a **Course**, then enter a **Grade** (A+, A, B+, B, C+, C, D, F).  
   Re‑submitting updates the grade. You can also remove an enrollment.

4. **View Reports**  
   Go to **Reports** to see:  
   - **Per‑Student GPA** (weighted by course credits).  
   - **Per‑Course Average Points** (A+=10, A=9, B+=8, B=7, C+=6, C=5, D=4, F=0).

## Tech Notes

- SQLite database file: `student_tracker.db` (auto‑created).  
- SQLAlchemy models: `Student`, `Course`, `Enrollment` with unique `(student, course)` constraint.  
- GPA is the weighted average of grade points by course credits, rounded to 2 decimals.

## Troubleshooting

- **Unique constraint errors** for Roll, Email, or Course Code → ensure values are unique.  
- **Database reset (local)**: delete `student_tracker.db`, run `flask --app app.py init-db`.

## Links
- Deployed App (as provided): https://student-tracker-final.onrender.com/
- GitHub Repo (as provided): https://github.com/Dasdipanwita/student-tracker-final
