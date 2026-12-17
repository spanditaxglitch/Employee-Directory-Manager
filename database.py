import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_FILE = os.path.join(BASE_DIR, "employees.db")
SCHEMA_FILE = os.path.join(BASE_DIR, "database", "database.sql")

def get_connection():
    #Return a connection to the local SQLite database.#
    return sqlite3.connect(DB_FILE)

def init_db():
    #Create the database table from database.sql and seed starter records.#
    with get_connection() as conn:
        cursor = conn.cursor()
        # Execute the SQL file to create the table
        with open(SCHEMA_FILE, "r") as f:
            cursor.executescript(f.read())

        # Seed default starter data if the table is empty
        cursor.execute("SELECT COUNT(*) FROM employees")
        if cursor.fetchone()[0] == 0:
            starter_data = [
                (101, "Aarav Sharma", "Engineering", 75000.0, "2024-03-15"),
                (102, "Priya Patel", "Human Resources", 62000.0, "2025-07-01"),
            ]
            cursor.executemany(
                "INSERT INTO employees (emp_id, name, department, salary, joining_date) VALUES (?, ?, ?, ?, ?)",
                starter_data
            )
        conn.commit()

def _row_to_dict(row):
    #Convert a SQLite row into a dict with an immutable joining_date tuple.#
    emp_id, name, department, salary, joining_date_str = row
    y, m, d = map(int, joining_date_str.split("-"))
    return {
        "emp_id": emp_id,
        "name": name,
        "department": department,
        "salary": salary,
        "joining_date": (y, m, d)  # Preserves immutable tuple structure
    }

def db_create_employee(emp_id, name, department, salary, joining_date_tuple):
    #INSERT a new employee record. Returns True on success, False if ID exists.#
    y, m, d = joining_date_tuple
    date_str = f"{y:04d}-{m:02d}-{d:02d}"
    try:
        with get_connection() as conn:
            conn.execute(
                "INSERT INTO employees (emp_id, name, department, salary, joining_date) VALUES (?, ?, ?, ?, ?)",
                (emp_id, name, department, salary, date_str)
            )
            conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False

def db_get_all_employees():
    #SELECT all employee records.#
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT emp_id, name, department, salary, joining_date FROM employees ORDER BY emp_id"
        ).fetchall()
    return [_row_to_dict(r) for r in rows]

def db_get_employee(emp_id):
    #SELECT a single employee by emp_id.#
    with get_connection() as conn:
        row = conn.execute(
            "SELECT emp_id, name, department, salary, joining_date FROM employees WHERE emp_id = ?",
            (emp_id,)
        ).fetchone()
    return _row_to_dict(row) if row else None

def db_update_employee(emp_id, field, value):
    #UPDATE a single allowed mutable field for an employee.#
    if field not in ("name", "department", "salary"):
        raise ValueError("Only name, department, and salary can be updated.")
    with get_connection() as conn:
        cursor = conn.execute(
            f"UPDATE employees SET {field} = ? WHERE emp_id = ?",
            (value, emp_id)
        )
        conn.commit()
        return cursor.rowcount > 0

def db_delete_employee(emp_id):
    #DELETE an employee record by emp_id.#
    with get_connection() as conn:
        cursor = conn.execute("DELETE FROM employees WHERE emp_id = ?", (emp_id,))
        conn.commit()
        return cursor.rowcount > 0

# Initialize the local SQLite database immediately
init_db()
print(f"Database ready: {DB_FILE} (loaded from {SCHEMA_FILE})")