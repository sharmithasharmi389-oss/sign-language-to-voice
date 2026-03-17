from flask import Flask, request, redirect, render_template_string
import sqlite3
import datetime

app = Flask(__name__)

# ---------- DATABASE ----------

def connect_db():
    conn = sqlite3.connect("fitness_pro.db")
    conn.row_factory = sqlite3.Row
    return conn


def create_tables():

    conn = connect_db()

    conn.execute("""
    CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    age INTEGER,
    height REAL,
    weight REAL
    )
    """)

    conn.execute("""
    CREATE TABLE IF NOT EXISTS activity(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    steps INTEGER,
    water INTEGER,
    workout TEXT,
    calories INTEGER,
    date TEXT
    )
    """)

    conn.commit()
    conn.close()

create_tables()


# ---------- BMI ----------

def bmi_calc(weight,height):

    h = height/100
    bmi = weight/(h*h)

    return round(bmi,2)


# ---------- LOGIN PAGE ----------

@app.route("/",methods=["GET","POST"])
def login():

    if request.method=="POST":

        username=request.form["username"]
        password=request.form["password"]

        if username=="admin" and password=="1234":
            return redirect("/home")

        else:
            return "Invalid Login"

    return render_template_string("""

    <html>

    <head>
    <title>Fitness Tracker</title>
    </head>

    <body>

    <h1 align="center">FITNESS TRACKER</h1>

    <h2 align="center">User Login</h2>

    <form method="POST" align="center">

    Username<br>
    <input type="text" name="username"><br><br>

    Password<br>
    <input type="password" name="password"><br><br>

    <button type="submit">Login</button>

    </form>

    </body>
    </html>

    """)


# ---------- HOME ----------

@app.route("/home")
def home():

    conn = connect_db()

    users = conn.execute("SELECT * FROM users").fetchall()

    conn.close()

    rows=""

    for u in users:

        bmi = bmi_calc(u["weight"],u["height"])

        rows += f"""
        <tr>
        <td>{u["name"]}</td>
        <td>{u["age"]}</td>
        <td>{u["height"]}</td>
        <td>{u["weight"]}</td>
        <td>{bmi}</td>
        <td>
        <a href='/add_activity/{u["id"]}'>Add Activity</a> |
        <a href='/history/{u["id"]}'>History</a>
        </td>
        </tr>
        """

    return render_template_string(f"""

    <h1 align="center">Fitness Tracker Dashboard</h1>

    <center>
    <a href="/add_user">Add User</a>
    </center>

    <br>

    <table border="1" align="center" cellpadding="10">

    <tr>
    <th>Name</th>
    <th>Age</th>
    <th>Height</th>
    <th>Weight</th>
    <th>BMI</th>
    <th>Action</th>
    </tr>

    {rows}

    </table>

    """)


# ---------- ADD USER ----------

@app.route("/add_user",methods=["GET","POST"])
def add_user():

    if request.method=="POST":

        name=request.form["name"]
        age=request.form["age"]
        height=request.form["height"]
        weight=request.form["weight"]

        conn=connect_db()

        conn.execute("""
        INSERT INTO users(name,age,height,weight)
        VALUES(?,?,?,?)
        """,(name,age,height,weight))

        conn.commit()
        conn.close()

        return redirect("/home")

    return render_template_string("""

    <h2 align="center">Add User</h2>

    <form method="POST" align="center">

    Name<br>
    <input type="text" name="name"><br><br>

    Age<br>
    <input type="number" name="age"><br><br>

    Height (cm)<br>
    <input type="number" name="height"><br><br>

    Weight (kg)<br>
    <input type="number" name="weight"><br><br>

    <button type="submit">Save</button>

    </form>

    """)


# ---------- ADD ACTIVITY ----------

@app.route("/add_activity/<int:id>",methods=["GET","POST"])
def add_activity(id):

    if request.method=="POST":

        steps=request.form["steps"]
        water=request.form["water"]
        workout=request.form["workout"]
        calories=request.form["calories"]

        date=str(datetime.date.today())

        conn=connect_db()

        conn.execute("""
        INSERT INTO activity(user_id,steps,water,workout,calories,date)
        VALUES(?,?,?,?,?,?)
        """,(id,steps,water,workout,calories,date))

        conn.commit()
        conn.close()

        return redirect("/home")

    return render_template_string("""

    <h2 align="center">Daily Activity</h2>

    <form method="POST" align="center">

    Steps Walked<br>
    <input type="number" name="steps"><br><br>

    Water Intake<br>
    <input type="number" name="water"><br><br>

    Workout<br>
    <input type="text" name="workout"><br><br>

    Calories Burned<br>
    <input type="number" name="calories"><br><br>

    <button type="submit">Save Activity</button>

    </form>

    """)


# ---------- HISTORY ----------

@app.route("/history/<int:id>")
def history(id):

    conn=connect_db()

    data=conn.execute("""
    SELECT * FROM activity
    WHERE user_id=?
    """,(id,)).fetchall()

    conn.close()

    rows=""

    for d in data:

        rows+=f"""
        <tr>
        <td>{d["date"]}</td>
        <td>{d["steps"]}</td>
        <td>{d["water"]}</td>
        <td>{d["workout"]}</td>
        <td>{d["calories"]}</td>
        </tr>
        """

    return render_template_string(f"""

    <h2 align="center">Activity History</h2>

    <table border="1" align="center" cellpadding="10">

    <tr>
    <th>Date</th>
    <th>Steps</th>
    <th>Water</th>
    <th>Workout</th>
    <th>Calories</th>
    </tr>

    {rows}

    </table>

    <br>
    <center>
    <a href="/home">Back</a>
    </center>

    """)


# ---------- RUN ----------

if __name__=="__main__":
    app.run(debug=True)
