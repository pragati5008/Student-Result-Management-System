import os
import uuid
from werkzeug.utils import secure_filename
import csv
from flask import make_response
from openpyxl import Workbook
from io import BytesIO
from flask import send_file
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph
from io import BytesIO
import csv
from io import StringIO
from flask import Response
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session
)
from openpyxl import Workbook
from functools import wraps
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "my_secret_key"


def initialize_database():

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    # -------------------------
    # Students Table
    # -------------------------

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS students(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        student_name TEXT NOT NULL,

        roll_number INTEGER UNIQUE,

        course TEXT,

        marks INTEGER,

        photo TEXT

    )
    """)

    # -------------------------
    # Users Table
    # -------------------------

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        username TEXT UNIQUE NOT NULL,

        password TEXT NOT NULL

    )
    """)

    # -------------------------
    # Default Admin
    # -------------------------

    cursor.execute("""
    INSERT OR IGNORE INTO users
    (username, password)
    VALUES (?, ?)
    """,
    (
        "admin",
        generate_password_hash("admin123")
    ))

    conn.commit()
    conn.close()


initialize_database()
 

def login_required(func):

    @wraps(func)
    def wrapper(*args, **kwargs):

        if "username" not in session:

            flash("Please login first.", "warning")

            return redirect(url_for("login"))

        return func(*args, **kwargs)

    return wrapper
 
@app.route("/")
@login_required
def home():

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    # -----------------------
    # Dashboard Statistics
    # -----------------------

    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(DISTINCT course) FROM students")
    total_courses = cursor.fetchone()[0]

    cursor.execute("SELECT MAX(marks) FROM students")
    highest_marks = cursor.fetchone()[0]

    cursor.execute("SELECT AVG(marks) FROM students")
    average_marks = cursor.fetchone()[0]

    average_marks = round(average_marks, 2) if average_marks else 0
    highest_marks = highest_marks if highest_marks else 0

    # -----------------------
    # Recent Students
    # -----------------------

    cursor.execute("""
        SELECT *
        FROM students
        ORDER BY id DESC
        LIMIT 5
    """)

    recent_students = cursor.fetchall()

    # -----------------------
    # Chart Data
    # -----------------------

    cursor.execute("""
        SELECT course, COUNT(*)
        FROM students
        GROUP BY course
    """)

    course_data = cursor.fetchall()

    chart_labels = [row[0] for row in course_data]
    chart_values = [row[1] for row in course_data]

    conn.close()

    return render_template(
        "index.html",
        total_students=total_students,
        total_courses=total_courses,
        highest_marks=highest_marks,
        average_marks=average_marks,
        recent_students=recent_students,
        chart_labels=chart_labels,
        chart_values=chart_values
    )




@app.route("/add-student", methods=["GET", "POST"])
@login_required
def add_student():

    if request.method == "GET":
        return render_template("add_student.html")

    # -----------------------
    # Read Form Data
    # -----------------------

    student_name = request.form["student_name"].strip()
    course = request.form["course"].strip()

    try:
        roll_number = int(request.form["roll_number"])
        marks = int(request.form["marks"])
    except ValueError:
        flash("Roll Number and Marks must be numbers.", "danger")
        return redirect(url_for("add_student"))

    # -----------------------
    # Validation
    # -----------------------

    if len(student_name) < 3:
        flash("Student name must contain at least 3 characters.", "danger")
        return redirect(url_for("add_student"))

    if roll_number <= 0:
        flash("Roll number must be greater than zero.", "danger")
        return redirect(url_for("add_student"))

    if marks < 0 or marks > 100:
        flash("Marks must be between 0 and 100.", "danger")
        return redirect(url_for("add_student"))

    if course == "":
        flash("Course cannot be empty.", "danger")
        return redirect(url_for("add_student"))

    # -----------------------
    # Image Upload
    # -----------------------

    photo = request.files["photo"]

    if photo.filename == "":
        flash("Please select a photo.", "danger")
        return redirect(url_for("add_student"))

    extension = photo.filename.rsplit(".", 1)[1].lower()

    if extension not in ["jpg", "jpeg", "png"]:
        flash("Only JPG, JPEG and PNG files are allowed.", "danger")
        return redirect(url_for("add_student"))

    filename = (
        str(uuid.uuid4())
        + "."
        + extension
    )

    upload_path = os.path.join(
        app.root_path,
        "static",
        "uploads",
        filename
    )

    photo.save(upload_path)

    # -----------------------
    # Database
    # -----------------------

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM students WHERE roll_number = ?",
        (roll_number,)
    )

    existing_student = cursor.fetchone()

    if existing_student:

        conn.close()

        flash("Roll number already exists!", "danger")

        return redirect(url_for("add_student"))

    cursor.execute(
        """
        INSERT INTO students
        (
            student_name,
            roll_number,
            course,
            marks,
            photo
        )
        VALUES
        (
            ?, ?, ?, ?, ?
        )
        """,
        (
            student_name,
            roll_number,
            course,
            marks,
            filename
        )
    )

    conn.commit()
    conn.close()

    flash("Student added successfully!", "success")

    return redirect(url_for("view_students"))


@app.route("/view-students")
@login_required
def view_students():

    search = request.args.get("search", "").strip()

    # Current page (default = 1)
    page = request.args.get("page", 1, type=int)

    # Number of records per page
    per_page = 10

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    if search:

        # Count total matching records
        cursor.execute(
            """
            SELECT COUNT(*)
            FROM students
            WHERE student_name LIKE ?
            """,
            ("%" + search + "%",)
        )

        total_students = cursor.fetchone()[0]

        # Fetch current page records
        cursor.execute(
            """
            SELECT *
            FROM students
            WHERE student_name LIKE ?
            ORDER BY id DESC
            LIMIT ? OFFSET ?
            """,
            (
                "%" + search + "%",
                per_page,
                (page - 1) * per_page
            )
        )

    else:

        # Count total records
        cursor.execute(
            """
            SELECT COUNT(*)
            FROM students
            """
        )

        total_students = cursor.fetchone()[0]

        # Fetch current page records
        cursor.execute(
            """
            SELECT *
            FROM students
            ORDER BY id DESC
            LIMIT ? OFFSET ?
            """,
            (
                per_page,
                (page - 1) * per_page
            )
        )

    students = cursor.fetchall()

    conn.close()

    # Calculate total pages
    total_pages = (
        total_students + per_page - 1
    ) // per_page

    return render_template(

        "view_students.html",

        students=students,

        search=search,

        page=page,

        total_pages=total_pages

    )





@app.route("/edit-student/<int:id>", methods=["GET", "POST"])
@login_required
def edit_student(id):

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    # -----------------------
    # Fetch Existing Student
    # -----------------------

    cursor.execute(
        "SELECT * FROM students WHERE id = ?",
        (id,)
    )

    student = cursor.fetchone()

    if not student:

        conn.close()

        flash("Student not found!", "danger")

        return redirect(url_for("view_students"))

    # -----------------------
    # POST
    # -----------------------

    if request.method == "POST":

        student_name = request.form["student_name"].strip()
        roll_number = request.form["roll_number"]
        course = request.form["course"].strip()
        marks = request.form["marks"]

        photo = request.files["photo"]

        # -----------------------
        # Keep Existing Photo
        # -----------------------

        filename = student[5]

        # -----------------------
        # Upload New Photo
        # -----------------------

        if photo and photo.filename != "":

            extension = photo.filename.rsplit(".", 1)[1].lower()

            if extension not in ["jpg", "jpeg", "png"]:

                flash(
                    "Only JPG, JPEG and PNG files are allowed.",
                    "danger"
                )

                conn.close()

                return redirect(
                    url_for("edit_student", id=id)
                )

            # Delete old photo

            if filename:

                old_photo = os.path.join(
                    app.root_path,
                    "static",
                    "uploads",
                    filename
                )

                if os.path.exists(old_photo):

                    os.remove(old_photo)

            # Save new photo

            filename = (
                str(uuid.uuid4())
                + "."
                + extension
            )

            upload_path = os.path.join(
                app.root_path,
                "static",
                "uploads",
                filename
            )

            photo.save(upload_path)

        # -----------------------
        # Update Database
        # -----------------------

        cursor.execute(
            """
            UPDATE students
            SET
                student_name = ?,
                roll_number = ?,
                course = ?,
                marks = ?,
                photo = ?
            WHERE id = ?
            """,
            (
                student_name,
                roll_number,
                course,
                marks,
                filename,
                id
            )
        )

        conn.commit()
        conn.close()

        flash(
            "Student updated successfully!",
            "success"
        )

        return redirect(url_for("view_students"))

    conn.close()

    return render_template(
        "edit_student.html",
        student=student
    )





@app.route("/delete-student", methods=["POST"])
@login_required
def delete_student():

    student_id = request.form.get("id")

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    # -----------------------
    # Fetch Student Photo
    # -----------------------

    cursor.execute(
        "SELECT photo FROM students WHERE id = ?",
        (student_id,)
    )

    student = cursor.fetchone()

    if student:

        filename = student[0]

        if filename:

            image_path = os.path.join(
                app.root_path,
                "static",
                "uploads",
                filename
            )

            if os.path.exists(image_path):

                os.remove(image_path)

    # -----------------------
    # Delete Student
    # -----------------------

    cursor.execute(
        "DELETE FROM students WHERE id = ?",
        (student_id,)
    )

    conn.commit()
    conn.close()

    flash(
        "Student deleted successfully!",
        "success"
    )

    return redirect(url_for("view_students"))


 
@app.route("/register", methods=["GET", "POST"])
def register():

    # --------------------------
    # Show Registration Page
    # --------------------------
    if request.method == "GET":
        return render_template("register.html")

    # --------------------------
    # Read Form Data
    # --------------------------
    username = request.form["username"].strip()
    password = request.form["password"]
    confirm_password = request.form["confirm_password"]

    # --------------------------
    # Validation
    # --------------------------

    if username == "":
        flash("Username cannot be empty!", "danger")
        return redirect(url_for("register"))

    if len(password) < 6:
        flash("Password must contain at least 6 characters.", "danger")
        return redirect(url_for("register"))

    if password != confirm_password:
        flash("Passwords do not match!", "danger")
        return redirect(url_for("register"))

    # --------------------------
    # Database Connection
    # --------------------------

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    # --------------------------
    # Check Duplicate Username
    # --------------------------

    cursor.execute(
        "SELECT * FROM users WHERE username = ?",
        (username,)
    )

    existing_user = cursor.fetchone()

    if existing_user:

        conn.close()

        flash("Username already exists!", "danger")

        return redirect(url_for("register"))

    # --------------------------
    # Hash Password
    # --------------------------

    hashed_password = generate_password_hash(password)

    # --------------------------
    # Insert New User
    # --------------------------

    cursor.execute(
        """
        INSERT INTO users(username, password)
        VALUES(?, ?)
        """,
        (username, hashed_password)
    )

    conn.commit()
    conn.close()

    flash("Registration Successful! Please login.", "success")

    return redirect(url_for("login"))

        

    
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "GET":
        return render_template("login.html")

    username = request.form["username"]
    password = request.form["password"]

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()
    cursor.execute(
    "SELECT * FROM users WHERE username = ?",
    (username,)
)

    user = cursor.fetchone()
    conn.close()

    if user and check_password_hash(user[2], password):
        session["username"] = username
        flash("Login Successful!", "success")
        return redirect(url_for("home"))
    else:
        flash("Invalid Username or Password!", "danger")
        return redirect(url_for("login"))
    
@app.route("/logout")
@login_required
def logout():

    session.clear()

    flash("Logged out successfully!", "success")

    return redirect(url_for("login"))

@app.route("/change-password", methods=["GET", "POST"])
@login_required
def change_password():

    # --------------------------
    # Show Page
    # --------------------------

    if request.method == "GET":
        return render_template("change_password.html")

    # --------------------------
    # Read Form Data
    # --------------------------

    current_password = request.form["current_password"]
    new_password = request.form["new_password"]
    confirm_password = request.form["confirm_password"]

    # --------------------------
    # Validate Passwords
    # --------------------------

    if new_password != confirm_password:

        flash("New passwords do not match!", "danger")

        return redirect(url_for("change_password"))

    if len(new_password) < 6:

        flash("Password must contain at least 6 characters.", "danger")

        return redirect(url_for("change_password"))

    # --------------------------
    # Database
    # --------------------------

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE username = ?",
        (session["username"],)
    )

    user = cursor.fetchone()

    # --------------------------
    # Check Current Password
    # --------------------------

    if not check_password_hash(user[2], current_password):

        conn.close()

        flash("Current password is incorrect!", "danger")

        return redirect(url_for("change_password"))

    # --------------------------
    # Hash New Password
    # --------------------------

    hashed_password = generate_password_hash(new_password)

    # --------------------------
    # Update Password
    # --------------------------

    cursor.execute(
        """
        UPDATE users
        SET password = ?
        WHERE username = ?
        """,
        (
            hashed_password,
            session["username"]
        )
    )

    conn.commit()
    conn.close()

    flash("Password changed successfully!", "success")

    return redirect(url_for("home"))

from io import StringIO
from flask import Response

@app.route("/export-csv")
@login_required
def export_csv():

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            student_name,
            roll_number,
            course,
            marks
        FROM students
        ORDER BY id
    """)

    students = cursor.fetchall()

    conn.close()

    # -------------------------
    # Create CSV in Memory
    # -------------------------

    output = StringIO()

    writer = csv.writer(output)

    # Header
    writer.writerow([
        "Student Name",
        "Roll Number",
        "Course",
        "Marks"
    ])

    # Data
    writer.writerows(students)

    # -------------------------
    # Return CSV File
    # -------------------------

    return Response(

        output.getvalue(),

        mimetype="text/csv",

        headers={
            "Content-Disposition":
            "attachment; filename=students.csv"
        }

    )
 
@app.route("/export-excel")
@login_required
def export_excel():

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            student_name,
            roll_number,
            course,
            marks
        FROM students
        ORDER BY id
    """)

    students = cursor.fetchall()

    conn.close()

    # -----------------------
    # Create Workbook
    # -----------------------

    workbook = Workbook()

    sheet = workbook.active

    sheet.title = "Students"

    # Header Row

    sheet.append([
        "Student Name",
        "Roll Number",
        "Course",
        "Marks"
    ])

    # Student Data

    for student in students:

        sheet.append(student)

    # -----------------------
    # Save Workbook to Memory
    # -----------------------

    output = BytesIO()

    workbook.save(output)

    output.seek(0)

    # -----------------------
    # Download File
    # -----------------------

    return send_file(

        output,

        download_name="students.xlsx",

        as_attachment=True,

        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

    )
@app.route("/export-pdf")
@login_required
def export_pdf():

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            student_name,
            roll_number,
            course,
            marks
        FROM students
        ORDER BY id
    """)

    students = cursor.fetchall()

    conn.close()

    # -------------------------
    # Create PDF in Memory
    # -------------------------

    buffer = BytesIO()

    doc = SimpleDocTemplate(buffer)

    elements = []

    styles = getSampleStyleSheet()

    title = Paragraph(
        "<b><font size='18'>Student Report</font></b>",
        styles["Title"]
    )

    elements.append(title)

    elements.append(Paragraph("<br/><br/>", styles["Normal"]))

    # -------------------------
    # Table Data
    # -------------------------

    data = []

    data.append([
        "Student Name",
        "Roll Number",
        "Course",
        "Marks"
    ])

    for student in students:

        data.append(list(student))

    table = Table(data)

    table.setStyle(

        TableStyle([

            ("BACKGROUND", (0,0), (-1,0), colors.darkblue),

            ("TEXTCOLOR", (0,0), (-1,0), colors.white),

            ("ALIGN", (0,0), (-1,-1), "CENTER"),

            ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),

            ("BOTTOMPADDING", (0,0), (-1,0), 10),

            ("BACKGROUND", (0,1), (-1,-1), colors.beige),

            ("GRID", (0,0), (-1,-1), 1, colors.grey)

        ])

    )

    elements.append(table)

    elements.append(Paragraph("<br/><br/>", styles["Normal"]))

    footer = Paragraph(
        "Generated by Student Result Management System",
        styles["Italic"]
    )

    elements.append(footer)

    doc.build(elements)

    buffer.seek(0)

    return send_file(

        buffer,

        as_attachment=True,

        download_name="students_report.pdf",

        mimetype="application/pdf"

    )

@app.route("/print-students")
@login_required
def print_students():

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM students
        ORDER BY id DESC
    """)

    students = cursor.fetchall()

    conn.close()

    return render_template(

        "print_students.html",

        students=students

    )


if __name__ == "__main__":
    app.run(debug=True)