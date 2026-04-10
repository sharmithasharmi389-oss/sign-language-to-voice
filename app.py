from flask import Flask, render_template, jsonify, request
import sqlite3
from detector import detect_hand

app = Flask(__name__)

# HOME PAGE
@app.route("/")
def home():
    return render_template("index.html")

# DETECTION
@app.route("/start", methods=["POST"])
def start():
    name = request.json.get("name")

    text = detect_hand()

    conn = sqlite3.connect("database.db")
    conn.execute("CREATE TABLE IF NOT EXISTS history (name TEXT, text TEXT)")
    conn.execute("INSERT INTO history VALUES (?,?)", (name, text))
    conn.commit()
    conn.close()

    return jsonify({"name": name, "text": text})

# DASHBOARD
@app.route("/dashboard")
def dashboard():
    conn = sqlite3.connect("database.db")
    data = conn.execute("SELECT * FROM history").fetchall()
    conn.close()
    return render_template("dashboard.html", data=data)

app.run(debug=True)