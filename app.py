from flask import Flask, render_template, request, redirect, session
from db import get_connection
import bcrypt


app = Flask(__name__)
app.secret_key = "secret123"   # session ke liye


app.config['SQLALCHEMY_DATABASE_URI'] = "mysql+pymysql://root:pAvNeSh22@localhost/flaskdb"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

@app.route("/")
def home():
    return redirect("/login")


# ================= REGISTER =================
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]

        # password hash
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

        try:
            query = "INSERT INTO users ( email) VALUES ( %s)"
            cursor.execute(query, (username, email, hashed_password))
            conn.commit()
        except Exception as e:
            return "Email already exists ❌"


        conn = get_connection()
        cursor = conn.cursor()

        query = "INSERT INTO users (username, email, password) VALUES (%s, %s, %s)"
        cursor.execute(query, (username, email, hashed_password))
        conn.commit()

        cursor.close()
        conn.close()

        return redirect("/login")

    return render_template("register.html")


# # ================= LOGIN =================
# @app.route("/login", methods=["GET", "POST"])
# def login():
#     if request.method == "POST":
#         username = request.form["username"]
#         password = request.form["password"]

#         conn = get_connection()
#         cursor = conn.cursor()

#         query = "SELECT * FROM users WHERE username=%s AND password=%s"
#         cursor.execute(query, (username, password))
#         user = cursor.fetchone()

#         cursor.close()
#         conn.close()

#         if user:
#             session["username"] = username
#             return redirect("/dashboard")
#         else:
#             return "Invalid Username or Password ❌"

#     return render_template("login.html")



# ================= LOGIN =================
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_connection()
        cursor = conn.cursor()

        # ⚠️ password query me nahi aayega
        query = "SELECT password FROM users WHERE username=%s"
        cursor.execute(query, (username,))
        result = cursor.fetchone()

        cursor.close()
        conn.close()

        if result:
            db_password = result[0]   # hashed password from DB

            if bcrypt.checkpw(password.encode('utf-8'), db_password.encode('utf-8')):
                session["username"] = username
                return redirect("/dashboard")

        return "Invalid Username or Password ❌"

    return render_template("login.html")




# ================= DASHBOARD =================
from datetime import datetime

@app.route("/dashboard")
def dashboard():
    # if "username" in session:
    #     # Get current date for display
    #     current_date = datetime.now().strftime("%A, %B %d, %Y")
        
    #     # You can add more data here for the dashboard
    #     dashboard_data = {
    #         "username": session["username"],
    #         "current_date": current_date,
    #         "total_students": 1245,
    #         "active_teachers": 48,
    #         "total_courses": 32,
    #         "attendance_rate": 94
    #     }
        
    #     return render_template("dashboard.html", **dashboard_data)
    # return redirect("/login")

    if "username" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    # Total students
    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    # Active teachers
    cursor.execute("SELECT COUNT(*) FROM teachers WHERE status='active'")
    active_teachers = cursor.fetchone()[0]

    # Total courses
    cursor.execute("SELECT COUNT(*) FROM courses")
    total_courses = cursor.fetchone()[0]

    cursor.close()
    conn.close()

    return render_template(
        "dashboard.html",
        username=session["username"],
        total_students=total_students,
        active_teachers=active_teachers,
        total_courses=total_courses
    )

@app.route("/add-student", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        course = request.form["course"]

        conn = get_connection()
        cursor = conn.cursor()

        query = "INSERT INTO students (name, email, course) VALUES (%s, %s, %s)"
        cursor.execute(query, (name, email, course))
        conn.commit()

        cursor.close()
        conn.close()

        return redirect("/dashboard")

    return render_template("add_student.html")

@app.route("/add-teacher", methods=["GET", "POST"])
def add_teacher():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        subject = request.form["subject"]

        conn = get_connection()
        cursor = conn.cursor()

        query = "INSERT INTO teachers (name, email, subject) VALUES (%s, %s, %s)"
        cursor.execute(query, (name, email, subject))
        conn.commit()

        cursor.close()
        conn.close()

        return redirect("/dashboard")

    return render_template("add_teacher.html")

@app.route("/add-course", methods=["GET", "POST"])
def add_course():
    if request.method == "POST":
        course_name = request.form["course_name"]

        conn = get_connection()
        cursor = conn.cursor()

        query = "INSERT INTO courses (course_name) VALUES (%s)"
        cursor.execute(query, (course_name,))
        conn.commit()

        cursor.close()
        conn.close()

        return redirect("/dashboard")

    return render_template("add_course.html")

# ================= LOGOUT =================
@app.route("/logout")
def logout():
    session.pop("username", None)
    return redirect("/login")


if __name__ == "__main__":
    app.run(debug=True)
