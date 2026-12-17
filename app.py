import os
import secrets
import datetime
import sqlite3
from functools import wraps
from flask import Flask, request, jsonify, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash

from database import (
    DB_FILE,
    db_get_all_employees,
    db_get_employee,
    db_create_employee,
    db_update_employee,
    db_delete_employee,
)

PORT = 5000
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

app = Flask(__name__, static_folder=os.path.join(ROOT_DIR, "frontend", "static"), static_url_path="/static")
TOKENS = {}                  # active login tokens -> username

# ---------------- user accounts (stored in the same employees.db) ----------------
# Passwords are saved as secure hashes, never as plain text.
# This only adds a separate "users" table; your employees table is untouched.
def users_conn():
    return sqlite3.connect(DB_FILE)          # DB_FILE comes from your database cell

with users_conn() as _c:
    _c.execute("""CREATE TABLE IF NOT EXISTS users (
                      username TEXT PRIMARY KEY,
                      password_hash TEXT NOT NULL)""")
    _c.commit()


# ---------------- helpers ----------------
def login_required(fn):
    @wraps(fn)
    def wrapper(*a, **kw):
        if request.headers.get("X-Auth-Token", "") not in TOKENS:
            return jsonify(error="Please log in again."), 401
        return fn(*a, **kw)
    return wrapper

def err(msg, code=400):
    return jsonify(error=msg), code

def to_json(emp):
    y, m, d = emp["joining_date"]
    return {**emp, "joining_date": f"{y:04d}-{m:02d}-{d:02d}"}

def parse_salary(v):
    s = float(v)
    if s < 0 or s != s:
        raise ValueError
    return s


# ---------------- API routes (they call YOUR db_* functions) ----------------
@app.post("/api/login")
def api_login():
    d = request.get_json(silent=True) or {}
    username = str(d.get("username", "")).strip().lower()   # usernames are not case-sensitive
    password = str(d.get("password", ""))
    if not username or not password:
        return err("Enter both a username and a password.")
    if len(username) > 50 or len(password) > 200:
        return err("Username or password is too long.")

    created = False
    with users_conn() as conn:
        row = conn.execute("SELECT password_hash FROM users WHERE username = ?", (username,)).fetchone()
        if row is None:
            # New username: save it together with the password used right now
            conn.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)",
                         (username, generate_password_hash(password)))
            conn.commit()
            created = True
        elif not check_password_hash(row[0], password):
            # Existing username: only the original password unlocks it
            return err("Wrong password for this username.", 401)

    token = secrets.token_hex(24)
    TOKENS[token] = username
    return jsonify(token=token, username=username, created=created)

@app.get("/api/me")
@login_required
def api_me():
    return jsonify(username=TOKENS[request.headers.get("X-Auth-Token", "")])

@app.post("/api/logout")
def api_logout():
    TOKENS.pop(request.headers.get("X-Auth-Token", ""), None)
    return jsonify(ok=True)

@app.get("/api/employees")
@login_required
def api_list():
    return jsonify([to_json(e) for e in db_get_all_employees()])

@app.post("/api/employees")
@login_required
def api_create():
    d = request.get_json(silent=True) or {}
    try:
        emp_id = int(d.get("emp_id"))
        if emp_id <= 0:
            raise ValueError
    except (TypeError, ValueError):
        return err("Employee ID must be a positive whole number.")
    name = str(d.get("name", "")).strip()
    dept = str(d.get("department", "")).strip()
    if not name or not dept:
        return err("Name and department are required.")
    try:
        salary = parse_salary(d.get("salary"))
    except (TypeError, ValueError):
        return err("Salary must be a number that is 0 or more.")
    try:
        dt = datetime.date.fromisoformat(str(d.get("joining_date", "")))
        if not (1950 <= dt.year <= 2100):
            raise ValueError
    except ValueError:
        return err("Joining date must be a real date between 1950 and 2100.")
    if db_get_employee(emp_id):
        return err(f"Employee ID {emp_id} already exists.", 409)
    if not db_create_employee(emp_id, name, dept, salary, (dt.year, dt.month, dt.day)):
        return err("Could not save this employee.", 409)
    return jsonify(to_json(db_get_employee(emp_id))), 201

@app.put("/api/employees/<int:emp_id>")
@login_required
def api_update(emp_id):
    if not db_get_employee(emp_id):
        return err(f"Employee ID {emp_id} was not found.", 404)
    d = request.get_json(silent=True) or {}
    changes = {}
    if "name" in d:
        changes["name"] = str(d["name"]).strip()
    if "department" in d:
        changes["department"] = str(d["department"]).strip()
    if "salary" in d:
        try:
            changes["salary"] = parse_salary(d["salary"])
        except (TypeError, ValueError):
            return err("Salary must be a number that is 0 or more.")
    if not changes or any(v == "" for v in changes.values()):
        return err("Name and department cannot be empty.")
    for field, value in changes.items():          # joining_date is never updated
        db_update_employee(emp_id, field, value)
    return jsonify(to_json(db_get_employee(emp_id)))

@app.delete("/api/employees/<int:emp_id>")
@login_required
def api_delete(emp_id):
    if not db_delete_employee(emp_id):
        return err(f"Employee ID {emp_id} was not found.", 404)
    return jsonify(ok=True)

@app.get("/")
def index():
    return send_from_directory(os.path.join(ROOT_DIR, "frontend"), "index.html")




# ---------------- start the local web server ----------------
if __name__ == "__main__":
    print("Open http://127.0.0.1:5000 in your browser.")
    print("Login: type any username + password. New usernames are created automatically.")
    app.run(host="127.0.0.1", port=PORT, debug=True)
