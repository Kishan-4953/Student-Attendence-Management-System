import os, secrets, ssl, time
from datetime import date
from functools import wraps
import pymysql
from flask import Flask, abort, flash, g, redirect, render_template, request, session, url_for

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY") or secrets.token_hex(16)


def connect():
    ca = os.getenv("DB_SSL_CA")  # only for cloud MySQL
    return pymysql.connect(
        host=os.getenv("DB_HOST", "localhost"), port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"), password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "attendance"), autocommit=True,
        cursorclass=pymysql.cursors.DictCursor,
        ssl=ssl.create_default_context(cafile=ca) if ca else None)


def query(sql, args=()):
    if "db" not in g:
        g.db = connect()
    with g.db.cursor() as cur:
        cur.execute(sql, args)
        return cur.fetchall()


@app.teardown_appcontext
def close(_):
    if "db" in g:
        g.db.close()


def init_db(tries=30):
    for attempt in range(tries):
        try:
            db = connect()
            break
        except pymysql.err.OperationalError:
            if attempt == tries - 1:
                raise
            time.sleep(2)
    with open("schema.sql") as f, db.cursor() as cur:
        for stmt in f.read().split(";"):
            if stmt.strip():
                cur.execute(stmt)
    db.close()


@app.before_request
def csrf():
    session.setdefault("token", secrets.token_hex(16))
    if request.method == "POST" and request.form.get("token") != session["token"]:
        abort(400)


def login_required(view):
    @wraps(view)
    def wrapped(*a, **k):
        if not session.get("user"):
            return redirect(url_for("login"))
        return view(*a, **k)
    return wrapped


@app.route("/health")
def health():
    return {"status": "ok"}


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if (request.form["username"] == os.getenv("ADMIN_USER", "admin")
                and request.form["password"] == os.getenv("ADMIN_PASSWORD", "admin123")):
            session["user"] = request.form["username"]
            return redirect(url_for("students"))
        flash("Wrong username or password")
    return render_template("login.html")


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/", methods=["GET", "POST"])
@login_required
def students():
    if request.method == "POST":
        usn, name = request.form["usn"].strip().upper(), request.form["name"].strip()
        if not usn or not name:
            flash("USN and name are required")
        else:
            try:
                query("INSERT INTO students (usn, name) VALUES (%s, %s)", (usn, name))
                flash("Student added")
            except pymysql.err.IntegrityError:
                flash("That USN already exists")
        return redirect(url_for("students"))
    return render_template("students.html", students=query("SELECT * FROM students ORDER BY usn"))


@app.route("/delete/<int:sid>", methods=["POST"])
@login_required
def delete(sid):
    query("DELETE FROM students WHERE id=%s", (sid,))
    flash("Student deleted")
    return redirect(url_for("students"))


@app.route("/attendance", methods=["GET", "POST"])
@login_required
def attendance():
    try:
        day = date.fromisoformat(request.values.get("day") or date.today().isoformat())
    except ValueError:
        abort(400)
    if request.method == "POST":
        for s in query("SELECT id FROM students"):
            status = request.form.get(f"s{s['id']}")
            if status in ("Present", "Absent"):
                query("INSERT INTO attendance (student_id, day, status) VALUES (%s, %s, %s) "
                      "ON DUPLICATE KEY UPDATE status=%s", (s["id"], day, status, status))
        flash("Attendance saved")
        return redirect(url_for("attendance", day=day.isoformat()))
    rows = query("SELECT s.*, a.status FROM students s LEFT JOIN attendance a "
                 "ON a.student_id=s.id AND a.day=%s ORDER BY s.usn", (day,))
    return render_template("attendance.html", students=rows, day=day.isoformat())


@app.route("/report")
@login_required
def report():
    rows = query("SELECT s.usn, s.name, COUNT(a.id) AS total, "
                 "COALESCE(SUM(a.status='Present'), 0) AS present FROM students s "
                 "LEFT JOIN attendance a ON a.student_id=s.id "
                 "GROUP BY s.id, s.usn, s.name ORDER BY s.usn")
    return render_template("report.html", rows=rows)


if __name__ == "__main__":
    init_db()
    from waitress import serve
    serve(app, host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
