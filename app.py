from flask import Flask, request, redirect, session
import sqlite3
import os
from werkzeug.utils import secure_filename
from datetime import datetime

app = Flask(__name__)
app.secret_key = "secret123"

UPLOAD_FOLDER = "static/uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)


# ================= DATABASE =================

def connect_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn


def create_tables():

    conn = connect_db()
    cur = conn.cursor()

    # EMPLOYEES TABLE
    cur.execute("""
    CREATE TABLE IF NOT EXISTS employees(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT,
        name TEXT,
        designation TEXT,
        email TEXT,
        photo TEXT
    )
    """)

    # TASK TABLE
    cur.execute("""
    CREATE TABLE IF NOT EXISTS tasks(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_id INTEGER,
        task TEXT,
        status TEXT
    )
    """)

    # ATTENDANCE TABLE
    cur.execute("""
    CREATE TABLE IF NOT EXISTS attendance(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_id INTEGER,
        status TEXT,
        date TEXT
    )
    """)

    conn.commit()

    # INSERT EMPLOYEES ONLY ONCE
    cur.execute("SELECT * FROM employees")
    data = cur.fetchall()

    if len(data) == 0:

        employees = [

            ("surya", "123", "J.Surya Kumari", "Deputy Manager", "surya@gmail.com", ""),

            ("thabussum", "123", "M.Thabussum", "Senior Technical Assistant", "thabussum@gmail.com", ""),

            ("bindu", "123", "T.Bindu Madhavi Tambisetty", "IT Admin", "bindu@gmail.com", ""),

            ("sumithra", "123", "K.Sumithra", "Assistant Manager Finance", "sumithra@gmail.com", ""),

            ("suguna", "123", "Y.Suguna", "Assistant Manager Administration", "suguna@gmail.com", ""),

            ("lakshmi", "123", "B.Lakshmi Devi", "Assistant Manager Administration", "lakshmi@gmail.com", ""),

            ("charunya", "123", "Charunya", "Assistant Manager Administration", "charunya@gmail.com", "")
        ]

        cur.executemany("""
        INSERT INTO employees
        (username,password,name,designation,email,photo)
        VALUES(?,?,?,?,?,?)
        """, employees)

        conn.commit()

    conn.close()


create_tables()


# ================= LOGIN =================

@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        # ADMIN LOGIN
        if username == "admin" and password == "admin123":

            session["admin"] = True
            return redirect("/admin")

        # EMPLOYEE LOGIN
        conn = connect_db()
        cur = conn.cursor()

        cur.execute("""
        SELECT * FROM employees
        WHERE username=? AND password=?
        """, (username, password))

        employee = cur.fetchone()

        conn.close()

        if employee:

            session["employee_id"] = employee["id"]
            return redirect("/employee")

    return """

<!DOCTYPE html>
<html>
<head>

<title>SSSIHL Login</title>

<style>

body{
    margin:0;
    font-family:Arial;
    background:linear-gradient(to right,#001f3f,#004080);
    display:flex;
    justify-content:center;
    align-items:center;
    height:100vh;
}

.login-box{
    background:white;
    padding:40px;
    width:350px;
    border-radius:20px;
    text-align:center;
    box-shadow:0px 0px 20px rgba(0,0,0,0.3);
}

h2{
    color:#001f3f;
}

input{
    width:100%;
    padding:12px;
    margin-top:15px;
    border-radius:10px;
    border:1px solid gray;
}

button{
    width:100%;
    padding:12px;
    margin-top:20px;
    border:none;
    background:#001f3f;
    color:white;
    border-radius:10px;
    font-size:16px;
}

button:hover{
    background:#004080;
}

</style>

</head>
<body>

<div class="login-box">

<h2>SRI SATHYA SAI INSTITUTE OF HIGHER LEARNING</h2>

<form method="POST">

<input type="text"
name="username"
placeholder="Username"
required>

<input type="password"
name="password"
placeholder="Password"
required>

<button type="submit">Login</button>

</form>

</div>

</body>
</html>
"""


# ================= ADMIN DASHBOARD =================

@app.route("/admin", methods=["GET", "POST"])
def admin():

    if "admin" not in session:
        return redirect("/")

    conn = connect_db()
    cur = conn.cursor()

    # ASSIGN TASK
    if request.method == "POST":

        employee_id = request.form["employee_id"]
        task = request.form["task"]

        cur.execute("""
        INSERT INTO tasks(employee_id,task,status)
        VALUES(?,?,?)
        """, (employee_id, task, "Pending"))

        conn.commit()

    # EMPLOYEES
    cur.execute("SELECT * FROM employees")
    employees = cur.fetchall()

    # TASKS
    cur.execute("""
    SELECT tasks.*, employees.name
    FROM tasks
    JOIN employees
    ON tasks.employee_id = employees.id
    """)

    tasks = cur.fetchall()

    # ATTENDANCE
    cur.execute("""
    SELECT attendance.*, employees.name
    FROM attendance
    JOIN employees
    ON attendance.employee_id = employees.id
    ORDER BY attendance.id DESC
    """)

    attendance = cur.fetchall()

    conn.close()

    html = """

<!DOCTYPE html>
<html>
<head>

<title>Admin Dashboard</title>

<style>

body{
    margin:0;
    font-family:Arial;
    background:#f0f2f5;
}

.header{
    background:#001f3f;
    color:white;
    padding:20px;
}

.container{
    padding:20px;
}

.card{
    background:white;
    padding:20px;
    margin-bottom:20px;
    border-radius:15px;
    box-shadow:0px 0px 10px rgba(0,0,0,0.1);
}

input,select{
    width:100%;
    padding:10px;
    margin-top:10px;
    border-radius:8px;
    border:1px solid gray;
}

button{
    background:#001f3f;
    color:white;
    border:none;
    padding:10px 20px;
    border-radius:8px;
    margin-top:15px;
}

img{
    width:70px;
    height:70px;
    border-radius:50%;
}

</style>

</head>
<body>

<div class="header">

<h1>Admin Dashboard</h1>

<a href="/logout" style="color:white;">Logout</a>

</div>

<div class="container">

<div class="card">

<h2>Assign Task</h2>

<form method="POST">

<select name="employee_id">
"""

    for emp in employees:

        html += f"""
<option value="{emp['id']}">
{emp['name']}
</option>
"""

    html += """

</select>

<input type="text"
name="task"
placeholder="Enter Task"
required>

<button type="submit">
Assign Task
</button>

</form>

</div>

<div class="card">

<h2>Employees</h2>
"""

    for emp in employees:

        photo = ""

        if emp["photo"]:
            photo = f'<img src="/static/uploads/{emp["photo"]}">'

        html += f"""

{photo}

<h3>{emp['name']}</h3>

<p>{emp['designation']}</p>

<p>{emp['email']}</p>

<hr>
"""

    html += """

</div>

<div class="card">

<h2>Attendance</h2>
"""

    for att in attendance:

        html += f"""

<p>
<b>{att['name']}</b><br>
Status : {att['status']}<br>
Date : {att['date']}
</p>

<hr>
"""

    html += """

</div>

<div class="card">

<h2>Tasks</h2>
"""

    for task in tasks:

        html += f"""

<p>
<b>{task['name']}</b><br>
Task : {task['task']}<br>
Status : {task['status']}
</p>

<hr>
"""

    html += """

</div>

</div>

</body>
</html>
"""

    return html


# ================= EMPLOYEE DASHBOARD =================

@app.route("/employee", methods=["GET", "POST"])
def employee():

    if "employee_id" not in session:
        return redirect("/")

    employee_id = session["employee_id"]

    conn = connect_db()
    cur = conn.cursor()

    # UPDATE PROFILE
    if request.method == "POST":

        name = request.form["name"]
        designation = request.form["designation"]
        email = request.form["email"]

        file = request.files["photo"]

        if file.filename != "":

            filename = secure_filename(file.filename)

            file.save(
                os.path.join(
                    app.config["UPLOAD_FOLDER"],
                    filename
                )
            )

            cur.execute("""
            UPDATE employees
            SET name=?,designation=?,email=?,photo=?
            WHERE id=?
            """, (
                name,
                designation,
                email,
                filename,
                employee_id
            ))

        else:

            cur.execute("""
            UPDATE employees
            SET name=?,designation=?,email=?
            WHERE id=?
            """, (
                name,
                designation,
                email,
                employee_id
            ))

        conn.commit()

    # EMPLOYEE DATA
    cur.execute("""
    SELECT * FROM employees
    WHERE id=?
    """, (employee_id,))

    employee = cur.fetchone()

    # TASKS
    cur.execute("""
    SELECT * FROM tasks
    WHERE employee_id=?
    """, (employee_id,))

    tasks = cur.fetchall()

    conn.close()

    photo = ""

    if employee["photo"]:
        photo = f'<img src="/static/uploads/{employee["photo"]}">'

    html = f"""

<!DOCTYPE html>
<html>
<head>

<title>Employee Dashboard</title>

<style>

body{{
    margin:0;
    font-family:Arial;
    background:#f0f2f5;
}}

.header{{
    background:#001f3f;
    color:white;
    padding:20px;
}}

.container{{
    padding:20px;
}}

.card{{
    background:white;
    padding:20px;
    border-radius:15px;
    margin-bottom:20px;
    box-shadow:0px 0px 10px rgba(0,0,0,0.1);
}}

input{{
    width:100%;
    padding:10px;
    margin-top:10px;
    border-radius:8px;
    border:1px solid gray;
}}

button{{
    background:#001f3f;
    color:white;
    border:none;
    padding:10px 20px;
    border-radius:8px;
    margin-top:10px;
}}

img{{
    width:120px;
    height:120px;
    border-radius:50%;
}}

</style>

</head>
<body>

<div class="header">

<h1>Employee Dashboard</h1>

<a href="/logout" style="color:white;">
Logout
</a>

</div>

<div class="container">

<div class="card">

<h2>Profile</h2>

{photo}

<form method="POST"
enctype="multipart/form-data">

<input type="text"
name="name"
value="{employee['name']}"
required>

<input type="text"
name="designation"
value="{employee['designation']}"
required>

<input type="email"
name="email"
value="{employee['email']}"
required>

<input type="file"
name="photo">

<button type="submit">
Update Details
</button>

</form>

</div>

<div class="card">

<h2>Attendance</h2>

<a href="/attendance/Present">

<button>
Present
</button>

</a>

<a href="/attendance/Leave">

<button>
Leave
</button>

</a>

</div>

<div class="card">

<h2>Tasks</h2>
"""

    for task in tasks:

        html += f"""

<p>
{task['task']}<br>
Status : {task['status']}
</p>
"""

        if task["status"] != "Completed":

            html += f"""

<a href="/complete_task/{task['id']}">

<button>
Task Completed
</button>

</a>
"""

        html += "<hr>"

    html += """

</div>

</div>

</body>
</html>
"""

    return html


# ================= ATTENDANCE =================

@app.route("/attendance/<status>")
def attendance(status):

    if "employee_id" not in session:
        return redirect("/")

    employee_id = session["employee_id"]

    current_date = datetime.now().strftime("%d-%m-%Y %I:%M %p")

    conn = connect_db()
    cur = conn.cursor()

    cur.execute("""
    INSERT INTO attendance(employee_id,status,date)
    VALUES(?,?,?)
    """, (employee_id, status, current_date))

    conn.commit()
    conn.close()

    return redirect("/employee")


# ================= COMPLETE TASK =================

@app.route("/complete_task/<int:id>")
def complete_task(id):

    conn = connect_db()
    cur = conn.cursor()

    cur.execute("""
    UPDATE tasks
    SET status='Completed'
    WHERE id=?
    """, (id,))

    conn.commit()
    conn.close()

    return redirect("/employee")


# ================= LOGOUT =================

@app.route("/logout")
def logout():

    session.clear()
    return redirect("/")


# ================= RUN =================

if __name__ == "__main__":
    app.run(debug=True)