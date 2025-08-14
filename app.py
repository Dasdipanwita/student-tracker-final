from flask import Flask, render_template, request, redirect, url_for, flash, Response
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import os
import csv
from io import StringIO

app = Flask(__name__)
app.config["SECRET_KEY"] = "supersecretkey"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///students.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

SUBJECTS = ["Math", "Science", "English", "History", "Art"]

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)
    def set_password(self, password): self.password = generate_password_hash(password)
    def check_password(self, password): return check_password_hash(self.password, password)

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    roll_number = db.Column(db.String(50), unique=True, nullable=False)
    grades = db.relationship("Grade", backref="student", cascade="all, delete-orphan")
    def average(self): return sum(g.score for g in self.grades) / len(self.grades) if self.grades else 0

class Grade(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    subject = db.Column(db.String(100), nullable=False)
    score = db.Column(db.Integer, nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey("student.id"), nullable=False)

@login_manager.user_loader
def load_user(user_id): return User.query.get(int(user_id))

def init_db():
    db.create_all()
    if not User.query.filter_by(username="admin").first():
        pwd = os.environ.get("ADMIN_PASSWORD", "admin")
        u = User(username="admin"); u.set_password(pwd); db.session.add(u); db.session.commit()

with app.app_context(): init_db()

@app.route("/")
@login_required
def home():
    stats = {
        'total_students': Student.query.count(),
        'total_grades': Grade.query.count()
    }
    return render_template("home.html", stats=stats)

@app.route("/students")
@login_required
def students():
    page = request.args.get("page", 1, type=int)
    search_query = request.args.get("search", "")
    query = Student.query
    if search_query:
        query = query.filter(Student.name.contains(search_query) | Student.roll_number.contains(search_query))
    students_pagination = query.order_by(Student.name).paginate(page=page, per_page=10, error_out=False)
    return render_template("index.html", students=students_pagination, search_query=search_query)

@app.route("/student/<int:student_id>")
@login_required
def view_student(student_id):
    student = Student.query.get_or_404(student_id)
    return render_template("student.html", student=student, subjects=SUBJECTS)

@app.route("/add_student", methods=["GET", "POST"])
@login_required
def add_student():
    if request.method == "POST":
        name, roll_number = request.form["name"], request.form["roll_number"]
        if Student.query.filter_by(roll_number=roll_number).first():
            flash("A student with this roll number already exists.", "error")
        else:
            db.session.add(Student(name=name, roll_number=roll_number)); db.session.commit()
            flash("Student added successfully!", "success")
            return redirect(url_for("students"))
    return render_template("add_student.html")

@app.route("/edit_student/<int:id>", methods=["GET", "POST"])
@login_required
def edit_student(id):
    student = Student.query.get_or_404(id)
    if request.method == "POST":
        student.name, student.roll_number = request.form["name"], request.form["roll_number"]
        db.session.commit(); flash("Student updated successfully!", "success")
        return redirect(url_for("students"))
    return render_template("edit_student.html", student=student)

@app.route("/delete_student/<int:id>", methods=["POST"])
@login_required
def delete_student(id):
    student = Student.query.get_or_404(id); db.session.delete(student); db.session.commit()
    flash("Student deleted successfully!", "success")
    return redirect(url_for("students"))

@app.route("/add_grade/<int:student_id>", methods=["POST"])
@login_required
def add_grade(student_id):
    score = request.form.get("score")
    if score and 0 <= int(score) <= 100:
        db.session.add(Grade(subject=request.form["subject"], score=int(score), student_id=student_id)); db.session.commit()
        flash("Grade added successfully!", "success")
    else: flash("Invalid score. Must be between 0 and 100.", "error")
    return redirect(url_for("view_student", student_id=student_id))

@app.route("/edit_grade/<int:grade_id>", methods=["POST"])
@login_required
def edit_grade(grade_id):
    grade = Grade.query.get_or_404(grade_id); score = request.form.get("score")
    if score and 0 <= int(score) <= 100:
        grade.subject, grade.score = request.form["subject"], int(score)
        db.session.commit(); flash("Grade updated successfully!", "success")
    else: flash("Invalid score.", "error")
    return redirect(url_for("view_student", student_id=grade.student_id))

@app.route("/delete_grade/<int:grade_id>", methods=["POST"])
@login_required
def delete_grade(grade_id):
    grade = Grade.query.get_or_404(grade_id); student_id = grade.student_id
    db.session.delete(grade); db.session.commit(); flash("Grade deleted successfully!", "success")
    return redirect(url_for("view_student", student_id=student_id))

@app.route("/reports")
@login_required
def reports():
    toppers = {}
    class_avg = {}
    for sub in SUBJECTS:
        # Find the highest grade for the subject
        top_grade = Grade.query.filter_by(subject=sub).order_by(Grade.score.desc()).first()

        if top_grade:
            # Package the topper's info into a dictionary
            toppers[sub] = {
                "name": top_grade.student.name,
                "roll_number": top_grade.student.roll_number,
                "score": top_grade.score
            }
        else:
            toppers[sub] = None

        # Calculate class average
        grades_for_sub = Grade.query.filter_by(subject=sub).all()
        if grades_for_sub:
            class_avg[sub] = round(sum(g.score for g in grades_for_sub) / len(grades_for_sub), 2)
        else:
            class_avg[sub] = "N/A"

    return render_template("reports.html", subjects=SUBJECTS, toppers=toppers, class_avg=class_avg)
@app.route("/export/grades.csv")
@login_required
def export_grades():
    si = StringIO(); cw = csv.writer(si)
    cw.writerow(["Roll Number", "Student Name", "Subject", "Score"])
    for grade in Grade.query.join(Student).order_by(Student.roll_number, Grade.subject).all():
        cw.writerow([grade.student.roll_number, grade.student.name, grade.subject, grade.score])
    return Response(si.getvalue(), mimetype="text/csv", headers={"Content-disposition": "attachment; filename=grades.csv"})

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = User.query.filter_by(username=request.form["username"]).first()
        if user and user.check_password(request.form["password"]):
            login_user(user); return redirect(url_for("home"))
        flash("Invalid username or password", "error")
    return render_template("login.html")

@app.route("/logout")
@login_required
def logout(): logout_user(); return redirect(url_for("login"))