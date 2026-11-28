import os
import sqlite3
from functools import wraps
from datetime import date
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
try:
    import mysql.connector
    from mysql.connector import Error
except ImportError:
    mysql = None
    Error = Exception
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "change-this-development-secret")
DB_TYPE = os.getenv("DB_TYPE", "sqlite").lower()
SQLITE_PATH = Path(os.getenv("SQLITE_PATH", str(Path(__file__).parent / "database" / "unitygig.db")))
SQLITE_PATH.parent.mkdir(parents=True, exist_ok=True)

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
 id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE,
 phone TEXT, password_hash TEXT NOT NULL, role TEXT NOT NULL DEFAULT 'customer', skills TEXT,
 completed_jobs INTEGER NOT NULL DEFAULT 0, is_available INTEGER NOT NULL DEFAULT 1,
 active INTEGER NOT NULL DEFAULT 1, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS services (
 id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL UNIQUE, description TEXT,
 price REAL NOT NULL DEFAULT 0, active INTEGER NOT NULL DEFAULT 1,
 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS bookings (
 id INTEGER PRIMARY KEY AUTOINCREMENT, customer_id INTEGER NOT NULL, service_id INTEGER NOT NULL,
 worker_id INTEGER NULL, service_date DATE NOT NULL, time_slot TEXT NOT NULL,
 address TEXT NOT NULL, notes TEXT, price REAL NOT NULL,
 status TEXT NOT NULL DEFAULT 'Pending', created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS allocations (
 id INTEGER PRIMARY KEY AUTOINCREMENT, booking_id INTEGER NOT NULL UNIQUE, worker_id INTEGER NOT NULL,
 allocated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""

def get_db():
    if DB_TYPE == "mysql":
        return mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"), user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""), database=os.getenv("DB_NAME", "unitygig"),
            port=int(os.getenv("DB_PORT", "3306"))
        )
    conn = sqlite3.connect(SQLITE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    return conn

def query_db(sql, params=(), one=False, commit=False):
    if DB_TYPE == "mysql":
        conn = get_db()
        cur = conn.cursor(dictionary=True)
    else:
        conn = get_db()
        cur = conn.cursor()
        sql = sql.replace("%s", "?")
    try:
        cur.execute(sql, params)
        if cur.with_rows if DB_TYPE == "mysql" else True:
            if one:
                row = cur.fetchone()
                result = dict(row) if DB_TYPE == "sqlite" and row is not None else row
            else:
                rows = cur.fetchall()
                result = [dict(row) for row in rows] if DB_TYPE == "sqlite" else rows
        else:
            result = None
        if commit:
            conn.commit()
        return result
    finally:
        cur.close()
        conn.close()

def init_database():
    if DB_TYPE == "mysql":
        return
    conn = sqlite3.connect(SQLITE_PATH)
    conn.executescript(SCHEMA)
    services = [
        ("Home Cleaning", "Reliable cleaning for your home", 499),
        ("Plumbing", "Tap, pipe and basic plumbing support", 299),
        ("Electrical Work", "Basic electrical assistance", 399),
        ("Gardening", "Garden care and maintenance", 349),
        ("Painting", "Small painting and touch-up jobs", 799),
        ("Household Help", "Everyday household assistance", 399),
    ]
    conn.executemany("INSERT OR IGNORE INTO services(name,description,price) VALUES(?,?,?)", services)
    sample_users = [
        ("UnityGig Admin", "admin@unitygig.in", "Admin demo account", generate_password_hash("Admin@123"), "admin", "", 0, 1, 1),
        ("Asha Worker", "worker@unitygig.in", "9876543210", generate_password_hash("Worker@123"), "worker", "Cleaning, Household Help", 0, 1, 1),
        ("Rahul Customer", "customer@unitygig.in", "9876543211", generate_password_hash("Customer@123"), "customer", "", 0, 1, 1),
    ]
    conn.executemany("""INSERT OR IGNORE INTO users
      (name,email,phone,password_hash,role,skills,completed_jobs,is_available,active)
      VALUES(?,?,?,?,?,?,?,?,?)""", sample_users)
    conn.commit()
    conn.close()

init_database()

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please sign in first.", "warning")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

def role_required(*roles):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if "user_id" not in session:
                return redirect(url_for("login"))
            if session.get("role") not in roles:
                flash("You do not have permission to view that page.", "danger")
                return redirect(url_for("dashboard"))
            return fn(*args, **kwargs)
        return wrapper
    return decorator

@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    services = query_db("SELECT * FROM services WHERE active=1 ORDER BY name")
    return render_template("index.html", services=services)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        role = request.form.get("role", "customer")
        password = request.form.get("password", "")
        skills = request.form.get("skills", "").strip()
        if not name or not email or not password or role not in ("customer", "worker") or len(password) < 6:
            flash("Enter valid details. Password must contain at least 6 characters.", "danger")
            return render_template("register.html")
        exists = query_db("SELECT id FROM users WHERE email=%s", (email,), one=True)
        if exists:
            flash("That email is already registered.", "danger")
            return render_template("register.html")
        query_db(
            """INSERT INTO users(name,email,phone,password_hash,role,skills)
               VALUES(%s,%s,%s,%s,%s,%s)""",
            (name, email, phone, generate_password_hash(password), role, skills),
            commit=True
        )
        flash("Account created. Please sign in.", "success")
        return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = query_db("SELECT * FROM users WHERE email=%s AND active=1", (email,), one=True)
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session.update(user_id=user["id"], name=user["name"], role=user["role"])
            flash(f"Welcome back, {user['name']}!", "success")
            return redirect(url_for("dashboard"))
        flash("Email or password is incorrect.", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("You have signed out.", "info")
    return redirect(url_for("index"))

@app.route("/dashboard")
@login_required
def dashboard():
    role = session["role"]
    if role == "admin":
        stats = {
            "bookings": query_db("SELECT COUNT(*) AS n FROM bookings", one=True)["n"],
            "workers": query_db("SELECT COUNT(*) AS n FROM users WHERE role='worker' AND active=1", one=True)["n"],
            "completed": query_db("SELECT COUNT(*) AS n FROM bookings WHERE status='Completed'", one=True)["n"],
            "pending": query_db("SELECT COUNT(*) AS n FROM bookings WHERE status='Pending'", one=True)["n"]
        }
        bookings = query_db("""SELECT b.*, s.name AS service_name, u.name AS customer_name,
                              w.name AS worker_name FROM bookings b
                              JOIN services s ON s.id=b.service_id
                              JOIN users u ON u.id=b.customer_id
                              LEFT JOIN users w ON w.id=b.worker_id
                              ORDER BY b.created_at DESC LIMIT 8""")
    elif role == "worker":
        stats = {
            "bookings": query_db("SELECT COUNT(*) AS n FROM bookings WHERE worker_id=%s", (session["user_id"],), one=True)["n"],
            "workers": query_db("SELECT completed_jobs AS n FROM users WHERE id=%s", (session["user_id"],), one=True)["n"],
            "completed": query_db("SELECT COUNT(*) AS n FROM bookings WHERE worker_id=%s AND status='Completed'", (session["user_id"],), one=True)["n"],
            "pending": query_db("SELECT COUNT(*) AS n FROM bookings WHERE status='Pending' AND worker_id IS NULL", one=True)["n"]
        }
        bookings = query_db("""SELECT b.*, s.name AS service_name, u.name AS customer_name
                              FROM bookings b JOIN services s ON s.id=b.service_id
                              JOIN users u ON u.id=b.customer_id
                              WHERE b.worker_id=%s ORDER BY b.created_at DESC""", (session["user_id"],))
    else:
        stats = {
            "bookings": query_db("SELECT COUNT(*) AS n FROM bookings WHERE customer_id=%s", (session["user_id"],), one=True)["n"],
            "workers": query_db("SELECT COUNT(*) AS n FROM services WHERE active=1", one=True)["n"],
            "completed": query_db("SELECT COUNT(*) AS n FROM bookings WHERE customer_id=%s AND status='Completed'", (session["user_id"],), one=True)["n"],
            "pending": query_db("SELECT COUNT(*) AS n FROM bookings WHERE customer_id=%s AND status IN ('Pending','Accepted')", (session["user_id"],), one=True)["n"]
        }
        bookings = query_db("""SELECT b.*, s.name AS service_name, w.name AS worker_name
                              FROM bookings b JOIN services s ON s.id=b.service_id
                              LEFT JOIN users w ON w.id=b.worker_id
                              WHERE b.customer_id=%s ORDER BY b.created_at DESC""", (session["user_id"],))
    return render_template("dashboard.html", stats=stats, bookings=bookings, role=role)

@app.route("/services")
@login_required
def services():
    items = query_db("SELECT * FROM services WHERE active=1 ORDER BY name")
    return render_template("services.html", services=items, today=date.today().isoformat())

@app.route("/book/<int:service_id>", methods=["POST"])
@login_required
@role_required("customer")
def book_service(service_id):
    service = query_db("SELECT * FROM services WHERE id=%s AND active=1", (service_id,), one=True)
    if not service:
        flash("That service is not available.", "danger")
        return redirect(url_for("services"))
    address = request.form.get("address", "").strip()
    service_date = request.form.get("service_date", "")
    time_slot = request.form.get("time_slot", "")
    notes = request.form.get("notes", "").strip()
    try:
        selected_date = date.fromisoformat(service_date)
    except ValueError:
        selected_date = None
    if not address or not selected_date or selected_date < date.today() or not time_slot:
        flash("Enter a valid address, future date and time slot.", "danger")
        return redirect(url_for("services"))
    query_db("""INSERT INTO bookings(customer_id,service_id,service_date,time_slot,address,notes,price)
                VALUES(%s,%s,%s,%s,%s,%s,%s)""",
             (session["user_id"], service_id, selected_date, time_slot, address, notes, service["price"]),
             commit=True)
    flash("Your booking request has been submitted.", "success")
    return redirect(url_for("dashboard"))

@app.route("/admin/bookings")
@login_required
@role_required("admin")
def admin_bookings():
    bookings = query_db("""SELECT b.*,s.name AS service_name,u.name AS customer_name,w.name AS worker_name
                          FROM bookings b JOIN services s ON s.id=b.service_id
                          JOIN users u ON u.id=b.customer_id LEFT JOIN users w ON w.id=b.worker_id
                          ORDER BY b.created_at DESC""")
    return render_template("admin_bookings.html", bookings=bookings)

@app.route("/admin/allocate/<int:booking_id>", methods=["POST"])
@login_required
@role_required("admin")
def allocate(booking_id):
    booking = query_db("SELECT * FROM bookings WHERE id=%s", (booking_id,), one=True)
    if not booking or booking["status"] != "Pending":
        flash("This booking is no longer pending.", "warning")
        return redirect(url_for("admin_bookings"))
    worker = query_db("""SELECT id,name,completed_jobs FROM users
                         WHERE role='worker' AND active=1 AND is_available=1
                         ORDER BY completed_jobs ASC, id ASC LIMIT 1""", one=True)
    if not worker:
        flash("No available workers are registered.", "warning")
        return redirect(url_for("admin_bookings"))
    conn = get_db()
    cur = conn.cursor()
    try:
        if DB_TYPE == "sqlite":
            cur.execute("UPDATE bookings SET worker_id=?,status='Accepted' WHERE id=? AND status='Pending'", (worker["id"], booking_id))
            cur.execute("INSERT OR IGNORE INTO allocations(booking_id,worker_id) VALUES(?,?)", (booking_id, worker["id"]))
        else:
            cur.execute("UPDATE bookings SET worker_id=%s,status='Accepted' WHERE id=%s AND status='Pending'", (worker["id"], booking_id))
            cur.execute("INSERT INTO allocations(booking_id,worker_id) VALUES(%s,%s)", (booking_id, worker["id"]))
        conn.commit()
        flash(f"Fairly allocated to {worker['name']}.", "success")
    except Exception:
        conn.rollback()
        flash("Allocation failed. Please try again.", "danger")
    finally:
        cur.close()
        conn.close()
    return redirect(url_for("admin_bookings"))

@app.route("/worker/jobs")
@login_required
@role_required("worker")
def worker_jobs():
    jobs = query_db("""SELECT b.*,s.name AS service_name,u.name AS customer_name
                       FROM bookings b JOIN services s ON s.id=b.service_id
                       JOIN users u ON u.id=b.customer_id
                       WHERE b.worker_id=%s ORDER BY b.created_at DESC""", (session["user_id"],))
    return render_template("worker_jobs.html", jobs=jobs)

@app.route("/worker/complete/<int:booking_id>", methods=["POST"])
@login_required
@role_required("worker")
def complete_job(booking_id):
    conn = get_db()
    cur = conn.cursor()
    try:
        if DB_TYPE == "sqlite":
            cur.execute("""UPDATE bookings SET status='Completed'
                           WHERE id=? AND worker_id=? AND status='Accepted'""",
                        (booking_id, session["user_id"]))
        else:
            cur.execute("""UPDATE bookings SET status='Completed'
                           WHERE id=%s AND worker_id=%s AND status='Accepted'""",
                        (booking_id, session["user_id"]))
        if cur.rowcount:
            if DB_TYPE == "sqlite":
                cur.execute("UPDATE users SET completed_jobs=completed_jobs+1 WHERE id=?", (session["user_id"],))
            else:
                cur.execute("UPDATE users SET completed_jobs=completed_jobs+1 WHERE id=%s", (session["user_id"],))
            conn.commit()
            flash("Job marked as completed. Thank you!", "success")
        else:
            conn.rollback()
            flash("This job cannot be marked complete.", "warning")
    finally:
        cur.close()
        conn.close()
    return redirect(url_for("worker_jobs"))

@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        skills = request.form.get("skills", "").strip()
        available = 1 if request.form.get("is_available") == "1" else 0
        if not name:
            flash("Name cannot be empty.", "danger")
        else:
            query_db("UPDATE users SET name=%s,phone=%s,skills=%s,is_available=%s WHERE id=%s",
                     (name, phone, skills, available, session["user_id"]), commit=True)
            session["name"] = name
            flash("Profile updated.", "success")
            return redirect(url_for("profile"))
    user = query_db("SELECT * FROM users WHERE id=%s", (session["user_id"],), one=True)
    return render_template("profile.html", user=user)

@app.route("/admin/services", methods=["GET", "POST"])
@login_required
@role_required("admin")
def admin_services():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        price = request.form.get("price", "0")
        try:
            price = float(price)
            if not name or price < 0:
                raise ValueError()
            query_db("INSERT INTO services(name,description,price) VALUES(%s,%s,%s)",
                     (name, description, price), commit=True)
            flash("Service added.", "success")
        except ValueError:
            flash("Enter a valid service name and price.", "danger")
    items = query_db("SELECT * FROM services ORDER BY active DESC,name")
    return render_template("admin_services.html", services=items)

@app.errorhandler(404)
def not_found(_):
    return render_template("error.html", message="Page not found."), 404

if __name__ == "__main__":
    app.run(debug=True)
