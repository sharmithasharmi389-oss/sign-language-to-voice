from flask import Flask, request, redirect, render_template_string
import sqlite3
import datetime
import json

app = Flask(__name__)

# ---------------- DATABASE ----------------

def connect_db():
    conn = sqlite3.connect("fitness.db")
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

# ---------------- BMI ----------------

def bmi_calc(weight, height):
    h = height / 100
    bmi = weight / (h * h)
    return round(bmi, 2)

# ---------------- LOGIN ----------------

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        if username == "admin" and password == "1234":
            return redirect("/home")
        else:
            return "Invalid Login"
    return render_template_string("""
<!DOCTYPE html>
<html>
<head>
<title>Fitness Tracker</title>
<style>
body{margin:0;font-family:Arial;height:100vh;display:flex;justify-content:center;align-items:center;background:linear-gradient(120deg,#1e3c72,#2a5298);}
.card{background:white;padding:30px;border-radius:10px;width:300px;text-align:center;}
input{width:90%;padding:10px;margin:10px;}
button{width:100%;padding:10px;background:#1e3c72;color:white;border:none;border-radius:5px;cursor:pointer;}
button:hover{opacity:0.9;}
</style>
</head>
<body>
<div class="card">
<h2>Fitness Tracker Login</h2>
<form method="POST">
<input name="username" placeholder="Username">
<input type="password" name="password" placeholder="Password">
<button>Login</button>
</form>
</div>
</body>
</html>
""")

# ---------------- HOME / DASHBOARD ----------------

@app.route("/home")
def home():
    conn = connect_db()
    users = conn.execute("SELECT * FROM users").fetchall()
    activities = conn.execute("SELECT * FROM activity").fetchall()
    conn.close()

    rows = ""
    steps = []
    labels = []

    for a in activities:
        steps.append(a["steps"])
        labels.append(a["date"])

    for u in users:
        bmi = bmi_calc(u["weight"], u["height"])
        rows += f"""
<tr>
<td>{u["name"]}</td>
<td>{u["age"]}</td>
<td>{u["height"]}</td>
<td>{u["weight"]}</td>
<td>{bmi}</td>
<td>
<a class="btn" href='/profile/{u["id"]}'>Profile</a>
<a class="btn green" href='/add_activity/{u["id"]}'>Activity</a>
<a class="btn red" href='/history/{u["id"]}'>History</a>
</td>
</tr>
"""

    html = f"""
<!DOCTYPE html>
<html>
<head>
<title>Fitness Tracker Dashboard</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;500;700&display=swap" rel="stylesheet">
<style>
*{{margin:0;padding:0;box-sizing:border-box;font-family:'Poppins',sans-serif;}}
body{{background:linear-gradient(135deg,#141e30,#243b55);color:white;min-height:100vh;}}
.navbar{{display:flex;justify-content:space-between;align-items:center;padding:20px 40px;background:rgba(255,255,255,0.1);backdrop-filter:blur(10px);}}
.navbar h1{{font-size:24px;}}
.navbar a{{color:white;text-decoration:none;background:#00c6ff;padding:10px 18px;border-radius:8px;}}
.container{{padding:40px;}}
.dashboard{{display:grid;grid-template-columns:repeat(3,1fr);gap:20px;margin-bottom:30px;}}
.card{{background:rgba(255,255,255,0.1);padding:25px;border-radius:15px;text-align:center;backdrop-filter:blur(8px);box-shadow:0 10px 20px rgba(0,0,0,0.3);}}
.card h2{{font-size:32px;margin-top:10px;}}
.chartBox{{background:rgba(255,255,255,0.1);padding:30px;border-radius:15px;margin-bottom:30px;}}
table{{width:100%;border-collapse:collapse;background:rgba(255,255,255,0.1);border-radius:10px;overflow:hidden;}}
th{{background:#00c6ff;padding:12px;}}
td{{padding:12px;text-align:center;}}
tr:nth-child(even){{background:rgba(255,255,255,0.05);}}
.btn{{padding:6px 10px;background:#3498db;color:white;text-decoration:none;border-radius:6px;margin:2px;}}
.green{{background:#2ecc71;}}
.red{{background:#e74c3c;}}
</style>
</head>
<body>
<div class="navbar">
<h1>🏋 Fitness Tracker</h1>
<a href="/add_user">+ Add User</a>
</div>
<div class="container">
<div class="dashboard">
<div class="card"><p>Total Users</p><h2>{len(users)}</h2></div>
<div class="card"><p>Total Activities</p><h2>{len(activities)}</h2></div>
<div class="card"><p>Total Steps</p><h2>{sum(steps) if steps else 0}</h2></div>
</div>
<div class="chartBox">
<h2>Daily Steps Chart</h2>
<canvas id="chart"></canvas>
</div>
<h2>User Records</h2>
<table>
<tr>
<th>Name</th>
<th>Age</th>
<th>Height</th>
<th>Weight</th>
<th>BMI</th>
<th>Actions</th>
</tr>
{rows}
</table>
</div>
<script>
var steps={json.dumps(steps)};
var labels={json.dumps(labels)};
new Chart(document.getElementById("chart"),{{
type:"line",
data:{{
labels:labels,
datasets:[{{
label:"Steps",
data:steps,
borderColor:"#00f2fe",
backgroundColor:"rgba(0,242,254,0.2)",
fill:true,
tension:0.4
}}]
}},
options:{{responsive:true}}
}});
</script>
</body>
</html>
"""
    return render_template_string(html)

# ---------------- ADD USER ----------------

@app.route("/add_user", methods=["GET", "POST"])
def add_user_page():
    if request.method=="POST":
        name = request.form["name"]
        age = request.form["age"]
        height = request.form["height"]
        weight = request.form["weight"]
        conn = connect_db()
        conn.execute(
            "INSERT INTO users(name,age,height,weight) VALUES(?,?,?,?)",
            (name, age, height, weight)
        )
        conn.commit()
        conn.close()
        return redirect("/home")
    
    return render_template_string("""
<!DOCTYPE html>
<html>
<head>
<title>Add User - Fitness Tracker</title>
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;500;700&display=swap" rel="stylesheet">
<style>
*{margin:0;padding:0;box-sizing:border-box;font-family:'Poppins',sans-serif;}
body{min-height:100vh;display:flex;justify-content:center;align-items:center;background:linear-gradient(135deg,#141e30,#243b55);color:white;}
.card{background:rgba(255,255,255,0.1);backdrop-filter:blur(10px);padding:40px;border-radius:20px;box-shadow:0 10px 30px rgba(0,0,0,0.5);width:350px;text-align:center;}
.card h2{margin-bottom:30px;}
input{width:90%;padding:12px;margin:10px 0;border-radius:8px;border:none;}
button{width:95%;padding:12px;margin-top:15px;border:none;border-radius:10px;background:#00c6ff;color:white;font-size:16px;cursor:pointer;transition:0.3s;}
button:hover{background:#0086b3;}
a{display:inline-block;margin-top:15px;color:#00c6ff;text-decoration:none;}
a:hover{opacity:0.8;}
</style>
</head>
<body>
<div class="card">
<h2>Add New User</h2>
<form method="POST">
<input name="name" placeholder="Name"><br>
<input name="age" placeholder="Age"><br>
<input name="height" placeholder="Height in cm"><br>
<input name="weight" placeholder="Weight in kg"><br>
<button>Save</button>
</form>
<a href="/home">Back to Dashboard</a>
</div>
</body>
</html>
""")

# ---------------- PROFILE ----------------

@app.route("/profile/<int:id>")
def profile(id):
    conn = connect_db()
    u = conn.execute("SELECT * FROM users WHERE id=?",(id,)).fetchone()
    conn.close()
    bmi = bmi_calc(u["weight"],u["height"])
    return render_template_string(f"""
<!DOCTYPE html>
<html>
<head>
<title>Profile - {u['name']}</title>
<style>
body{{display:flex;justify-content:center;align-items:center;height:100vh;background:linear-gradient(135deg,#141e30,#243b55);color:white;font-family:Arial;}}
.card{{background:rgba(255,255,255,0.1);backdrop-filter:blur(10px);padding:40px;border-radius:20px;text-align:center;}}
a{{color:#00c6ff;text-decoration:none;}}
a:hover{{opacity:0.8;}}
</style>
</head>
<body>
<div class="card">
<h2>User Profile</h2>
<p>Name: {u['name']}</p>
<p>Age: {u['age']}</p>
<p>Height: {u['height']}</p>
<p>Weight: {u['weight']}</p>
<p>BMI: {bmi}</p>
<a href="/home">Back to Dashboard</a>
</div>
</body>
</html>
""")

# ---------------- ADD ACTIVITY ----------------

@app.route("/add_activity/<int:id>",methods=["GET","POST"])
def add_activity(id):
    if request.method=="POST":
        steps = request.form["steps"]
        water = request.form["water"]
        workout = request.form["workout"]
        calories = request.form["calories"]
        date = str(datetime.date.today())
        conn = connect_db()
        conn.execute("""
INSERT INTO activity(user_id,steps,water,workout,calories,date)
VALUES(?,?,?,?,?,?)
""",(id,steps,water,workout,calories,date))
        conn.commit()
        conn.close()
        return redirect("/home")
    
    return render_template_string("""
<!DOCTYPE html>
<html>
<head>
<title>Add Activity</title>
<style>
body{display:flex;justify-content:center;align-items:center;height:100vh;background:linear-gradient(135deg,#141e30,#243b55);color:white;font-family:Arial;}
.card{background:rgba(255,255,255,0.1);backdrop-filter:blur(10px);padding:40px;border-radius:20px;text-align:center;}
input{width:90%;padding:12px;margin:10px 0;border-radius:8px;border:none;}
button{width:95%;padding:12px;margin-top:15px;border:none;border-radius:10px;background:#00c6ff;color:white;font-size:16px;cursor:pointer;transition:0.3s;}
button:hover{background:#0086b3;}
a{display:inline-block;margin-top:15px;color:#00c6ff;text-decoration:none;}
a:hover{opacity:0.8;}
</style>
</head>
<body>
<div class="card">
<h2>Add Activity</h2>
<form method="POST">
<input name="steps" placeholder="Steps"><br>
<input name="water" placeholder="Water (ml)"><br>
<input name="workout" placeholder="Workout Type"><br>
<input name="calories" placeholder="Calories Burned"><br>
<button>Save</button>
</form>
<a href="/home">Back to Dashboard</a>
</div>
</body>
</html>
""")

# ---------------- HISTORY ----------------

@app.route("/history/<int:id>")
def history(id):
    conn = connect_db()
    data = conn.execute("SELECT * FROM activity WHERE user_id=?",(id,)).fetchall()
    conn.close()
    rows=""
    for d in data:
        rows += f"""
<tr>
<td>{d['date']}</td>
<td>{d['steps']}</td>
<td>{d['water']}</td>
<td>{d['workout']}</td>
<td>{d['calories']}</td>
</tr>
"""
    return render_template_string(f"""
<!DOCTYPE html>
<html>
<head>
<title>Activity History</title>
<style>
body{{display:flex;justify-content:center;align-items:center;flex-direction:column;height:100vh;background:linear-gradient(135deg,#141e30,#243b55);color:white;font-family:Arial;}}
table{{border-collapse:collapse;width:80%;background:rgba(255,255,255,0.1);border-radius:10px;overflow:hidden;}}
th{{background:#00c6ff;padding:12px;}}
td{{padding:12px;text-align:center;}}
tr:nth-child(even){{background:rgba(255,255,255,0.05);}}
a{{margin-top:20px;color:#00c6ff;text-decoration:none;}}
a:hover{{opacity:0.8;}}
</style>
</head>
<body>
<h2>Activity History</h2>
<table>
<tr>
<th>Date</th>
<th>Steps</th>
<th>Water</th>
<th>Workout</th>
<th>Calories</th>
</tr>
{rows}
</table>
<a href="/home">Back to Dashboard</a>
</body>
</html>
""")

# ---------------- RUN ----------------

if __name__=="__main__":
    app.run(debug=True)