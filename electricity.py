from flask import Flask, request, redirect, render_template_string
import sqlite3
import datetime

app = Flask(__name__)

# DATABASE CONNECTION
def connect_db():
    conn = sqlite3.connect("electricity.db")
    conn.row_factory = sqlite3.Row
    return conn


# CREATE TABLES
def create_tables():

    conn = connect_db()

    conn.execute("""
    CREATE TABLE IF NOT EXISTS consumers(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        meter TEXT,
        phone TEXT,
        address TEXT
    )
    """)

    conn.execute("""
    CREATE TABLE IF NOT EXISTS bills(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        consumer_id INTEGER,
        month TEXT,
        units INTEGER,
        amount INTEGER,
        status TEXT
    )
    """)

    conn.commit()
    conn.close()

create_tables()


# BILL CALCULATION (SLAB)
def calculate_bill(units):

    if units <= 100:
        return units * 3

    elif units <= 200:
        return units * 5

    else:
        return units * 7


# HOME PAGE
@app.route("/")
def home():

    conn = connect_db()

    consumers = conn.execute(
        "SELECT * FROM consumers"
    ).fetchall()

    conn.close()

    rows=""

    for c in consumers:

        rows += f"""
        <tr>
        <td>{c['name']}</td>
        <td>{c['meter']}</td>
        <td>{c['phone']}</td>
        <td>
        <a href='/reading/{c['id']}'>Add Reading</a> |
        <a href='/bills/{c['id']}'>Bills</a> |
        <a href='/delete/{c['id']}'>Delete</a>
        </td>
        </tr>
        """

    return render_template_string(f"""

    <h1 align="center">Electricity Bill Management System</h1>

    <center>
    <a href="/add">Add Consumer</a> |
    <a href="/admin">Admin Panel</a>
    </center>

    <br>

    <table border="1" align="center" cellpadding="10">

    <tr>
    <th>Name</th>
    <th>Meter</th>
    <th>Phone</th>
    <th>Actions</th>
    </tr>

    {rows}

    </table>

    """)


# ADD CONSUMER
@app.route("/add",methods=["GET","POST"])
def add():

    if request.method=="POST":

        name=request.form["name"]
        meter=request.form["meter"]
        phone=request.form["phone"]
        address=request.form["address"]

        conn=connect_db()

        conn.execute(
        "INSERT INTO consumers(name,meter,phone,address) VALUES(?,?,?,?)",
        (name,meter,phone,address)
        )

        conn.commit()
        conn.close()

        return redirect("/")

    return render_template_string("""

    <h2 align="center">Add Consumer</h2>

    <form method="POST" align="center">

    Name:<br>
    <input type="text" name="name"><br><br>

    Meter Number:<br>
    <input type="text" name="meter"><br><br>

    Phone:<br>
    <input type="text" name="phone"><br><br>

    Address:<br>
    <input type="text" name="address"><br><br>

    <button type="submit">Save</button>

    </form>

    """)


# ADD READING
@app.route("/reading/<int:id>",methods=["GET","POST"])
def reading(id):

    if request.method=="POST":

        units=int(request.form["units"])

        amount=calculate_bill(units)

        month=datetime.datetime.now().strftime("%B")

        conn=connect_db()

        conn.execute("""
        INSERT INTO bills
        (consumer_id,month,units,amount,status)
        VALUES(?,?,?,?,?)
        """,(id,month,units,amount,"Unpaid"))

        conn.commit()
        conn.close()

        return redirect(f"/bills/{id}")

    return render_template_string("""

    <h2 align="center">Enter Meter Reading</h2>

    <form method="POST" align="center">

    Units:<br>
    <input type="number" name="units"><br><br>

    <button type="submit">Generate Bill</button>

    </form>

    """)


# VIEW BILLS
@app.route("/bills/<int:id>")
def bills(id):

    conn=connect_db()

    data=conn.execute("""
    SELECT * FROM bills
    WHERE consumer_id=?
    """,(id,)).fetchall()

    conn.close()

    rows=""

    for b in data:

        rows+=f"""
        <tr>
        <td>{b['month']}</td>
        <td>{b['units']}</td>
        <td>₹{b['amount']}</td>
        <td>{b['status']}</td>
        <td>
        <a href='/pay/{b['id']}'>Pay</a>
        </td>
        </tr>
        """

    return render_template_string(f"""

    <h2 align="center">Bill History</h2>

    <table border="1" align="center" cellpadding="10">

    <tr>
    <th>Month</th>
    <th>Units</th>
    <th>Amount</th>
    <th>Status</th>
    <th>Action</th>
    </tr>

    {rows}

    </table>

    """)


# PAY BILL
@app.route("/pay/<int:id>")
def pay(id):

    conn=connect_db()

    conn.execute(
    "UPDATE bills SET status='Paid' WHERE id=?",(id,)
    )

    conn.commit()
    conn.close()

    return redirect("/admin")


# DELETE CONSUMER
@app.route("/delete/<int:id>")
def delete(id):

    conn=connect_db()

    conn.execute(
    "DELETE FROM consumers WHERE id=?",(id,)
    )

    conn.commit()
    conn.close()

    return redirect("/")


# ADMIN PANEL
@app.route("/admin")
def admin():

    conn=connect_db()

    bills=conn.execute("""
    SELECT consumers.name,month,units,amount,status
    FROM bills
    JOIN consumers
    ON consumers.id=bills.consumer_id
    """).fetchall()

    conn.close()

    rows=""

    for b in bills:

        rows+=f"""
        <tr>
        <td>{b['name']}</td>
        <td>{b['month']}</td>
        <td>{b['units']}</td>
        <td>₹{b['amount']}</td>
        <td>{b['status']}</td>
        </tr>
        """

    return render_template_string(f"""

    <h2 align="center">Admin Dashboard</h2>

    <table border="1" align="center" cellpadding="10">

    <tr>
    <th>Name</th>
    <th>Month</th>
    <th>Units</th>
    <th>Amount</th>
    <th>Status</th>
    </tr>

    {rows}

    </table>

    """)
    

# RUN SERVER
if __name__=="__main__":
    app.run(debug=True)