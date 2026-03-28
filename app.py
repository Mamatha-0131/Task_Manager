
from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "supersecretkey"

def get_db():
    conn = sqlite3.connect("tasks.db")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    db = get_db()
    db.execute('''CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE,
                    password TEXT)''')
    db.execute('''CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    title TEXT,
                    priority TEXT,
                    due_date TEXT,
                    status TEXT)''')
    db.commit()

@app.route("/")
def home():
    return redirect(url_for("login"))

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = generate_password_hash(request.form["password"])
        try:
            db = get_db()
            db.execute("INSERT INTO users (username,password) VALUES (?,?)",(username,password))
            db.commit()
            flash("Registered successfully! Please login.")
            return redirect(url_for("login"))
        except:
            flash("Username already exists")
    return render_template("register.html")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        db = get_db()
        user = db.execute("SELECT * FROM users WHERE username=?",(username,)).fetchone()
        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            return redirect(url_for("dashboard"))
        flash("Invalid credentials")
    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))
    db = get_db()
    tasks = db.execute("SELECT * FROM tasks WHERE user_id=?",(session["user_id"],)).fetchall()
    return render_template("dashboard.html", tasks=tasks)

@app.route("/add", methods=["POST"])
def add():
    db = get_db()
    db.execute("INSERT INTO tasks (user_id,title,priority,due_date,status) VALUES (?,?,?,?,?)",
               (session["user_id"], request.form["title"], request.form["priority"], request.form["due_date"], "Pending"))
    db.commit()
    return redirect(url_for("dashboard"))

@app.route("/complete/<int:id>")
def complete(id):
    db = get_db()
    db.execute("UPDATE tasks SET status='Completed' WHERE id=?", (id,))
    db.commit()
    return redirect(url_for("dashboard"))

@app.route("/delete/<int:id>")
def delete(id):
    db = get_db()
    db.execute("DELETE FROM tasks WHERE id=?", (id,))
    db.commit()
    return redirect(url_for("dashboard"))

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
