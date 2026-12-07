
from flask import (
    Flask, render_template, request,
    redirect, url_for, session, flash
)
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from datetime import date
import sqlite3
import os

app = Flask(__name__)

# Secret key
app.secret_key = os.environ.get(
    "SECRET_KEY",
    "taskmanager-local-development-key"
)

DATABASE = "tasks.db"


# --------------------------------
# DATABASE CONNECTION
# --------------------------------

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# --------------------------------
# DATABASE INITIALIZATION
# --------------------------------

def init_db():

    conn = get_db_connection()

    # Users table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
    """)

    # Tasks table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            completed INTEGER NOT NULL DEFAULT 0
        )
    """)

    # Check existing columns
    columns = {
        row["name"]
        for row in conn.execute(
            "PRAGMA table_info(tasks)"
        ).fetchall()
    }

    # Add priority column
    if "priority" not in columns:
        conn.execute("""
            ALTER TABLE tasks
            ADD COLUMN priority TEXT NOT NULL DEFAULT 'Medium'
        """)

    # Add due date column
    if "due_date" not in columns:
        conn.execute("""
            ALTER TABLE tasks
            ADD COLUMN due_date TEXT
        """)

    # Add user ID column
    if "user_id" not in columns:
        conn.execute("""
            ALTER TABLE tasks
            ADD COLUMN user_id INTEGER
            REFERENCES users(id)
        """)

    conn.commit()
    conn.close()


# --------------------------------
# LOGIN REQUIRED
# --------------------------------

def login_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if "user_id" not in session:
            return redirect(url_for("login"))

        return function(*args, **kwargs)

    return wrapper


# --------------------------------
# REGISTER
# --------------------------------

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form.get(
            "username", ""
        ).strip()

        password = request.form.get("password", "")

        if not username or not password:
            flash("Enter username and password.")
            return redirect(url_for("register"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.")
            return redirect(url_for("register"))

        conn = get_db_connection()

        try:

            cursor = conn.execute("""
                INSERT INTO users (username, password)
                VALUES (?, ?)
            """, (
                username,
                generate_password_hash(password)
            ))

            user_id = cursor.lastrowid

            # Assign existing unowned tasks
            conn.execute("""
                UPDATE tasks
                SET user_id = ?
                WHERE user_id IS NULL
            """, (user_id,))

            conn.commit()

            session.clear()
            session["user_id"] = user_id
            session["username"] = username

            conn.close()

            return redirect(url_for("home"))

        except sqlite3.IntegrityError:

            conn.rollback()
            conn.close()

            flash("Username already exists.")

            return redirect(url_for("register"))

    return render_template("register.html")


# --------------------------------
# LOGIN
# --------------------------------

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get(
            "username", ""
        ).strip()

        password = request.form.get("password", "")

        conn = get_db_connection()

        user = conn.execute("""
            SELECT * FROM users
            WHERE username = ?
        """, (username,)).fetchone()

        conn.close()

        if user and check_password_hash(
            user["password"], password
        ):

            session.clear()

            session["user_id"] = user["id"]
            session["username"] = user["username"]

            return redirect(url_for("home"))

        flash("Incorrect username or password.")

    return render_template("login.html")


# --------------------------------
# LOGOUT
# --------------------------------

@app.route("/logout")
@login_required
def logout():

    session.clear()

    return redirect(url_for("login"))


# --------------------------------
# DASHBOARD
# --------------------------------

@app.route("/", methods=["GET", "POST"])
@login_required
def home():

    conn = get_db_connection()

    user_id = session["user_id"]

    # ADD NEW TASK
    if request.method == "POST":

        title = request.form.get(
            "title", ""
        ).strip()

        priority = request.form.get(
            "priority", "Medium"
        )

        due_date = request.form.get(
            "due_date"
        ) or None

        if priority not in ["High", "Medium", "Low"]:
            priority = "Medium"

        if title:

            conn.execute("""
                INSERT INTO tasks
                (title, priority, due_date, user_id)
                VALUES (?, ?, ?, ?)
            """, (
                title,
                priority,
                due_date,
                user_id
            ))

            conn.commit()

        conn.close()

        return redirect(url_for("home"))

    # SEARCH
    search = request.args.get(
        "search", ""
    ).strip()

    # FILTERS
    priority_filter = request.args.get(
        "priority", ""
    )

    status_filter = request.args.get(
        "status", ""
    )

    conditions = ["user_id = ?"]
    params = [user_id]

    if search:

        conditions.append("title LIKE ?")
        params.append(f"%{search}%")

    if priority_filter in ["High", "Medium", "Low"]:

        conditions.append("priority = ?")
        params.append(priority_filter)

    if status_filter == "pending":

        conditions.append("completed = 0")

    elif status_filter == "completed":

        conditions.append("completed = 1")

    # GET FILTERED TASKS
    tasks = conn.execute(f"""
        SELECT * FROM tasks
        WHERE {" AND ".join(conditions)}
        ORDER BY
            CASE priority
                WHEN 'High' THEN 1
                WHEN 'Medium' THEN 2
                ELSE 3
            END,
            id DESC
    """, params).fetchall()

    # DASHBOARD ANALYTICS
    today = date.today().isoformat()

    stats = conn.execute("""
        SELECT
            COUNT(*) AS total,

            SUM(
                CASE WHEN completed = 1
                THEN 1 ELSE 0 END
            ) AS completed,

            SUM(
                CASE WHEN completed = 0
                THEN 1 ELSE 0 END
            ) AS pending,

            SUM(
                CASE
                    WHEN completed = 0
                    AND due_date IS NOT NULL
                    AND due_date < ?
                    THEN 1
                    ELSE 0
                END
            ) AS overdue

        FROM tasks
        WHERE user_id = ?

    """, (today, user_id)).fetchone()

    total = stats["total"] or 0
    completed = stats["completed"] or 0
    pending = stats["pending"] or 0
    overdue = stats["overdue"] or 0

    # COMPLETION PERCENTAGE
    completion_rate = (
        round((completed / total) * 100)
        if total > 0 else 0
    )

    conn.close()

    return render_template(
        "index.html",
        tasks=tasks,
        total=total,
        completed=completed,
        pending=pending,
        overdue=overdue,
        completion_rate=completion_rate,
        search=search,
        priority_filter=priority_filter,
        status_filter=status_filter,
        today=today
    )


# --------------------------------
# COMPLETE TASK
# --------------------------------

@app.route("/complete/<int:task_id>", methods=["POST"])
@login_required
def complete_task(task_id):

    conn = get_db_connection()

    conn.execute("""
        UPDATE tasks
        SET completed = 1
        WHERE id = ? AND user_id = ?
    """, (
        task_id,
        session["user_id"]
    ))

    conn.commit()
    conn.close()

    return redirect(url_for("home"))


# --------------------------------
# DELETE TASK
# --------------------------------

@app.route("/delete/<int:task_id>", methods=["POST"])
@login_required
def delete_task(task_id):

    conn = get_db_connection()

    conn.execute("""
        DELETE FROM tasks
        WHERE id = ? AND user_id = ?
    """, (
        task_id,
        session["user_id"]
    ))

    conn.commit()
    conn.close()

    return redirect(url_for("home"))


# --------------------------------
# EDIT TASK
# --------------------------------

@app.route("/edit/<int:task_id>", methods=["GET", "POST"])
@login_required
def edit_task(task_id):

    conn = get_db_connection()

    user_id = session["user_id"]

    task = conn.execute("""
        SELECT * FROM tasks
        WHERE id = ? AND user_id = ?
    """, (
        task_id,
        user_id
    )).fetchone()

    if task is None:

        conn.close()

        return "Task not found", 404

    if request.method == "POST":

        title = request.form.get(
            "title", ""
        ).strip()

        priority = request.form.get(
            "priority", "Medium"
        )

        due_date = request.form.get(
            "due_date"
        ) or None

        if not title:

            conn.close()

            flash("Task name cannot be empty.")

            return redirect(
                url_for("edit_task", task_id=task_id)
            )

        if priority not in ["High", "Medium", "Low"]:
            priority = "Medium"

        conn.execute("""
            UPDATE tasks
            SET title = ?,
                priority = ?,
                due_date = ?
            WHERE id = ? AND user_id = ?
        """, (
            title,
            priority,
            due_date,
            task_id,
            user_id
        ))

        conn.commit()
        conn.close()

        return redirect(url_for("home"))

    conn.close()

    return render_template(
        "edit.html",
        task=task
    )


# --------------------------------
# RUN APPLICATION
# --------------------------------

if __name__ == "__main__":

    init_db()

    app.run(
        debug=True,
        port=5001
    )
