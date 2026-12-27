"""
Python Class - online tests and coding practice.

Start the site:   python app.py            (then open http://<this-computer>:5000)
Options:          python app.py --port 8000
The first visit asks you to create the tutor (admin) account.
"""
import base64
import csv
import io
import json
import os
import random
import re
import secrets
import socket
import sqlite3
import sys
import time
from datetime import datetime
from functools import wraps

from flask import (Flask, Response, abort, flash, g, jsonify, redirect,
                   render_template, request, session, url_for)
from markupsafe import Markup, escape
from werkzeug.security import check_password_hash, generate_password_hash

from content import UNITS, UNIT_BY_ID, get_problem
from forms import FEEDBACK_FIELDS, PROFILE_FIELDS, RATING_LABELS, parse as parse_form
from runner import grade, run_code

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get("PYCLASS_DATA", os.path.join(BASE, "data"))
os.makedirs(DATA, exist_ok=True)
DB_PATH = os.path.join(DATA, "classroom.db")
KEY_PATH = os.path.join(DATA, "secret.key")
QUIZ_GRACE_SECONDS = 120
STATUSES = ("locked", "open", "closed")


def _secret_key():
    if not os.path.exists(KEY_PATH):
        with open(KEY_PATH, "w") as f:
            f.write(secrets.token_hex(32))
    with open(KEY_PATH) as f:
        return f.read().strip()


app = Flask(__name__)
if os.environ.get("PYCLASS_BEHIND_PROXY"):      # running behind nginx (see setup_server.sh)
    from werkzeug.middleware.proxy_fix import ProxyFix
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
app.config.update(SECRET_KEY=_secret_key(), SESSION_COOKIE_HTTPONLY=True,
                  SESSION_COOKIE_SAMESITE="Lax", MAX_CONTENT_LENGTH=1024 * 1024,
                  PERMANENT_SESSION_LIFETIME=60 * 60 * 12)

# ------------------------------------------------------------------ database
SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL COLLATE NOCASE,
  full_name TEXT NOT NULL DEFAULT '', password_hash TEXT NOT NULL,
  is_admin INTEGER NOT NULL DEFAULT 0, created_at REAL NOT NULL);
CREATE TABLE IF NOT EXISTS unit_status (unit_id TEXT PRIMARY KEY, status TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS quiz_attempts (
  id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, unit_id TEXT NOT NULL,
  started_at REAL NOT NULL, submitted_at REAL, answers TEXT, score INTEGER, total INTEGER,
  late INTEGER NOT NULL DEFAULT 0, UNIQUE(user_id, unit_id));
CREATE TABLE IF NOT EXISTS submissions (
  id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, unit_id TEXT NOT NULL, problem_id TEXT NOT NULL,
  code TEXT NOT NULL, passed INTEGER NOT NULL, total INTEGER NOT NULL, details TEXT, created_at REAL NOT NULL);
CREATE INDEX IF NOT EXISTS sub_idx ON submissions(user_id, unit_id, problem_id);
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS profiles (user_id INTEGER PRIMARY KEY, data TEXT NOT NULL, updated_at REAL NOT NULL);
CREATE TABLE IF NOT EXISTS feedback (user_id INTEGER PRIMARY KEY, data TEXT NOT NULL, submitted_at REAL NOT NULL);
CREATE TABLE IF NOT EXISTS cert_downloads (
  user_id INTEGER PRIMARY KEY, name TEXT NOT NULL, last_at REAL NOT NULL,
  times INTEGER NOT NULL DEFAULT 1, locked INTEGER NOT NULL DEFAULT 1);
"""


def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH, timeout=20)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(SCHEMA)
    cols = [r[1] for r in conn.execute("PRAGMA table_info(users)")]
    if "approved" not in cols:      # added for self sign-up; existing accounts stay approved
        conn.execute("ALTER TABLE users ADD COLUMN approved INTEGER NOT NULL DEFAULT 1")
    conn.execute("PRAGMA journal_mode=WAL")
    conn.commit()
    conn.close()


def unit_statuses():
    rows = db().execute("SELECT unit_id, status FROM unit_status").fetchall()
    st = {u["id"]: "locked" for u in UNITS}
    st.update({r["unit_id"]: r["status"] for r in rows if r["unit_id"] in st})
    return st


def unit_status(uid):
    return unit_statuses().get(uid, "locked")


SETTING_DEFAULTS = {"signup_open": "0", "join_code": "", "signup_approval": "0", "feedback_open": "0",
                    "cert_open": "0", "cert_min": "50", "cert_course": "Basic Python Programming",
                    "cert_org": "VNS Technologies", "cert_tutor": "Silambarasan S",
                    "cert_tutor2": "Sumathi Rajagopal"}
CERT_UNIT = "final"     # the unit whose quiz a student must finish to earn a certificate


def settings():
    st = dict(SETTING_DEFAULTS)
    st.update({r["key"]: r["value"] for r in db().execute("SELECT key, value FROM settings")})
    return st


def set_setting(key, value):
    db().execute("INSERT INTO settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                 (key, str(value)))


def get_profile(user_id):
    r = db().execute("SELECT data FROM profiles WHERE user_id = ?", (user_id,)).fetchone()
    return json.loads(r["data"]) if r else {}


def save_profile(user_id, values):
    db().execute("INSERT INTO profiles (user_id, data, updated_at) VALUES (?,?,?) ON CONFLICT(user_id) DO UPDATE "
                 "SET data = excluded.data, updated_at = excluded.updated_at", (user_id, json.dumps(values), time.time()))


def profile_complete(p):
    return all(p.get(f["name"]) for f in PROFILE_FIELDS if f["required"])


def get_feedback(user_id):
    r = db().execute("SELECT data, submitted_at FROM feedback WHERE user_id = ?", (user_id,)).fetchone()
    return (json.loads(r["data"]), r["submitted_at"]) if r else ({}, None)


def cert_download(user_id):
    """The student's certificate download record, or None if they have not downloaded it."""
    return db().execute("SELECT * FROM cert_downloads WHERE user_id = ?", (user_id,)).fetchone()


def claim_cert_download(user_id, name):
    """Use up the student's one download. False if it is already used and the tutor has not unlocked it.
    A single SQL statement, so two clicks at the same moment cannot both succeed."""
    cur = db().execute("""INSERT INTO cert_downloads (user_id, name, last_at) VALUES (?,?,?)
                          ON CONFLICT(user_id) DO UPDATE SET name = excluded.name, last_at = excluded.last_at,
                          times = times + 1, locked = 1 WHERE locked = 0""", (user_id, name, time.time()))
    db().commit()
    return cur.rowcount == 1


def signature(name):
    """A tutor's signature as an embedded image, or "" if there is none. The file is
    signatures/<name>.png, e.g. "Sumathi Rajagopal" -> signatures/sumathi-rajagopal.png.
    It is matched by name so a signature never appears above someone else's name."""
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    path = os.path.join(BASE, "signatures", slug + ".png")
    if not slug or not os.path.isfile(path):
        return ""
    with open(path, "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode("ascii")


app.jinja_env.globals["signature"] = signature


def final_attempt(user_id):
    """The student's submitted final quiz, or None."""
    return db().execute("SELECT * FROM quiz_attempts WHERE user_id = ? AND unit_id = ? AND submitted_at IS NOT NULL",
                        (user_id, CERT_UNIT)).fetchone()


def certificate_for(user, st):
    """What to print on a student's certificate, or None if they have not earned it."""
    att = final_attempt(user["id"])
    if not att or att["score"] * 100 < int(st["cert_min"]) * att["total"]:
        return None
    d = datetime.fromtimestamp(att["submitted_at"])
    return {"name": user["full_name"] or user["username"], "date": f"{d.day} {d:%B %Y}",
            "number": f"PY-{d.year}-{user['id']:04d}"}

# ------------------------------------------------------------------ helpers


def fmt_time(ts):
    if not ts:
        return ""
    return datetime.fromtimestamp(ts).strftime("%d %b %Y, %I:%M %p")


def md(text):
    """Very small markdown: ```code```, `code`, **bold**, - lists, 1. lists, paragraphs."""
    out = []
    parts = re.split(r"```\n?(.*?)\n?```", text, flags=re.S)
    for i, part in enumerate(parts):
        if i % 2 == 1:
            out.append("<pre class='sample'>" + str(escape(part)) + "</pre>")
            continue
        for block in re.split(r"\n\s*\n", part.strip("\n")):
            if not block.strip():
                continue
            lines = block.split("\n")
            if all(l.startswith("- ") for l in lines):
                out.append("<ul>" + "".join("<li>" + _inline(l[2:]) + "</li>" for l in lines) + "</ul>")
            elif all(re.match(r"\d+\. ", l) for l in lines):
                out.append("<ol>" + "".join("<li>" + _inline(re.sub(r"^\d+\. ", "", l)) + "</li>" for l in lines) + "</ol>")
            else:
                out.append("<p>" + "<br>".join(_inline(l) for l in lines) + "</p>")
    return Markup("".join(out))


def _inline(s):
    s = str(escape(s))
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    return s


app.jinja_env.filters["md"] = md
app.jinja_env.filters["time"] = fmt_time


def csrf_token():
    if "csrf" not in session:
        session["csrf"] = secrets.token_hex(16)
    return session["csrf"]


app.jinja_env.globals["csrf_token"] = csrf_token


@app.before_request
def check_csrf():
    if request.method == "POST":
        sent = request.form.get("csrf") or request.headers.get("X-CSRF-Token")
        if not sent or sent != session.get("csrf"):
            if request.is_json or request.path.startswith("/api/"):
                return jsonify(error="Your session expired. Please reload the page."), 400
            flash("Your session expired. Please try again.", "error")
            return redirect(request.url)


def current_user():
    if "uid" not in session:
        return None
    if "user" not in g:
        g.user = db().execute("SELECT * FROM users WHERE id = ?", (session["uid"],)).fetchone()
    return g.user


@app.context_processor
def inject():
    me = current_user()
    extra = {}
    if me and not me["is_admin"] and request.endpoint not in ("static",):
        st = settings()
        extra = {"profile_missing": not profile_complete(get_profile(me["id"])),
                 "feedback_open": st["feedback_open"] == "1",
                 "feedback_done": get_feedback(me["id"])[1] is not None,
                 "cert_ready": st["cert_open"] == "1" and certificate_for(me, st) is not None}
        if extra["cert_ready"]:
            d = cert_download(me["id"])
            extra["cert_locked"] = bool(d and d["locked"])
    return {"me": me, "units": UNITS, **extra}


def login_required(f):
    @wraps(f)
    def wrapper(*a, **kw):
        if not current_user():
            return redirect(url_for("login", next=request.path))
        return f(*a, **kw)
    return wrapper


def admin_required(f):
    @wraps(f)
    def wrapper(*a, **kw):
        u = current_user()
        if not u:
            return redirect(url_for("login", next=request.path))
        if not u["is_admin"]:
            abort(403)
        return f(*a, **kw)
    return wrapper


def need_unit(uid):
    unit = UNIT_BY_ID.get(uid)
    if not unit:
        abort(404)
    status = unit_status(uid)
    if not current_user()["is_admin"] and status == "locked":
        flash("That day is not open yet.", "error")
        abort(redirect(url_for("home")))
    return unit, status


def quiz_order(user_id, unit):
    order = list(range(len(unit["quiz"])))
    random.Random(f"{user_id}-{unit['id']}").shuffle(order)
    return order


def best_scores(user_id):
    """{(unit_id, problem_id): (best_passed, total)}"""
    rows = db().execute("""SELECT unit_id, problem_id, MAX(passed) AS best, MAX(total) AS total
                           FROM submissions WHERE user_id = ? GROUP BY unit_id, problem_id""", (user_id,)).fetchall()
    return {(r["unit_id"], r["problem_id"]): (r["best"], r["total"]) for r in rows}


def quiz_attempts(user_id):
    rows = db().execute("SELECT * FROM quiz_attempts WHERE user_id = ?", (user_id,)).fetchall()
    return {r["unit_id"]: r for r in rows}


def unit_summary(user_id):
    best = best_scores(user_id)
    atts = quiz_attempts(user_id)
    out = {}
    for u in UNITS:
        a = atts.get(u["id"])
        solved = sum(1 for p in u["problems"] if best.get((u["id"], p["id"]), (0, 1))[0] == len(p["tests"]))
        out[u["id"]] = {
            "quiz_done": bool(a and a["submitted_at"]),
            "quiz_started": bool(a),
            "quiz_score": a["score"] if a and a["submitted_at"] else None,
            "quiz_total": len(u["quiz"]),
            "late": bool(a and a["late"]),
            "solved": solved, "problems": len(u["problems"]),
            "best": {p["id"]: best.get((u["id"], p["id"])) for p in u["problems"]},
        }
    return out

# ------------------------------------------------------------------ auth


def admin_exists():
    return db().execute("SELECT 1 FROM users WHERE is_admin = 1 LIMIT 1").fetchone() is not None


@app.route("/setup", methods=["GET", "POST"])
def setup():
    if admin_exists():
        return redirect(url_for("login"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        name = request.form.get("full_name", "").strip()
        pw = request.form.get("password", "")
        if not re.fullmatch(r"[A-Za-z0-9_.-]{3,30}", username):
            flash("Username: 3-30 letters, numbers, dots, dashes or underscores.", "error")
        elif len(pw) < 6:
            flash("Password must be at least 6 characters.", "error")
        else:
            db().execute("INSERT INTO users (username, full_name, password_hash, is_admin, created_at) VALUES (?,?,?,1,?)",
                         (username, name or username, generate_password_hash(pw), time.time()))
            db().commit()
            flash("Tutor account created. Please sign in.", "ok")
            return redirect(url_for("login"))
    return render_template("setup.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if not admin_exists():
        return redirect(url_for("setup"))
    if request.method == "POST":
        u = db().execute("SELECT * FROM users WHERE username = ?", (request.form.get("username", "").strip(),)).fetchone()
        if u and check_password_hash(u["password_hash"], request.form.get("password", "")):
            if not u["approved"]:
                flash("Your account is waiting for your tutor's approval. Please try again later.", "error")
                return render_template("login.html", signup_open=settings()["signup_open"] == "1")
            session.clear()
            session.permanent = True
            session["uid"] = u["id"]
            nxt = request.args.get("next", "")
            return redirect(nxt if nxt.startswith("/") and not nxt.startswith("//") else url_for("home"))
        flash("Wrong username or password.", "error")
    return render_template("login.html", signup_open=settings()["signup_open"] == "1")


@app.route("/register", methods=["GET", "POST"])
def register():
    if not admin_exists():
        return redirect(url_for("setup"))
    st = settings()
    if st["signup_open"] != "1":
        return render_template("message.html", title="Sign-up is closed",
                               text="Please ask your tutor for an account, or to open sign-up."), 403
    form = {"username": "", "full_name": ""}
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        name = " ".join(request.form.get("full_name", "").split())
        pw = request.form.get("password", "")
        prof, prof_errors = parse_form(PROFILE_FIELDS, request.form)
        form = {"username": username, "full_name": name, **prof}
        if st["join_code"] and request.form.get("join_code", "").strip().lower() != st["join_code"].lower():
            flash("The class code is not correct. Ask your tutor for it.", "error")
        elif not re.fullmatch(r"[A-Za-z0-9_.-]{3,30}", username):
            flash("Username: 3-30 letters or numbers (dots, dashes and underscores are also OK, no spaces).", "error")
        elif len(name) < 2:
            flash("Please enter your full name.", "error")
        elif len(pw) < 6:
            flash("Password must be at least 6 characters.", "error")
        elif pw != request.form.get("confirm", ""):
            flash("The two passwords do not match.", "error")
        elif prof_errors:
            for e in prof_errors:
                flash(e, "error")
        else:
            approved = 0 if st["signup_approval"] == "1" else 1
            try:
                cur = db().execute("INSERT INTO users (username, full_name, password_hash, created_at, approved) VALUES (?,?,?,?,?)",
                                   (username, name, generate_password_hash(pw), time.time(), approved))
                save_profile(cur.lastrowid, prof)
                db().commit()
            except sqlite3.IntegrityError:
                flash("That username is already taken - please choose another.", "error")
                return render_template("register.html", st=st, form=form, fields=PROFILE_FIELDS)
            if approved:
                flash("Account created. You can sign in now.", "ok")
            else:
                flash("Account created. Your tutor must approve it before you can sign in.", "ok")
            return redirect(url_for("login"))
    return render_template("register.html", st=st, form=form, fields=PROFILE_FIELDS)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/password", methods=["GET", "POST"])
@login_required
def change_password():
    """The password form lives on the My details / My account page."""
    if request.method == "POST":
        u = current_user()
        if not check_password_hash(u["password_hash"], request.form.get("old", "")):
            flash("Your current password is not correct.", "error")
        elif len(request.form.get("new", "")) < 6:
            flash("New password must be at least 6 characters.", "error")
        elif request.form.get("new") != request.form.get("confirm"):
            flash("The two new passwords do not match.", "error")
        else:
            db().execute("UPDATE users SET password_hash = ? WHERE id = ?", (generate_password_hash(request.form["new"]), u["id"]))
            db().commit()
            flash("Password changed.", "ok")
    return redirect(url_for("profile") + "#password")


# ------------------------------------------------------------------ student pages


@app.route("/")
@login_required
def home():
    if current_user()["is_admin"]:
        return redirect(url_for("admin_home"))
    return render_template("dashboard.html", statuses=unit_statuses(), summary=unit_summary(current_user()["id"]))


@app.route("/unit/<uid>")
@login_required
def unit_page(uid):
    unit, status = need_unit(uid)
    me = current_user()
    summary = unit_summary(me["id"])[uid]
    return render_template("unit.html", unit=unit, status=status, s=summary)


@app.route("/unit/<uid>/quiz", methods=["GET", "POST"])
@login_required
def quiz(uid):
    unit, status = need_unit(uid)
    me = current_user()
    if me["is_admin"]:
        return render_template("quiz_review.html", unit=unit, order=list(range(len(unit["quiz"]))),
                               answers={}, attempt=None, preview=True)
    att = db().execute("SELECT * FROM quiz_attempts WHERE user_id = ? AND unit_id = ?", (me["id"], uid)).fetchone()
    if att and att["submitted_at"]:
        return redirect(url_for("quiz_result", uid=uid))
    if status != "open":
        flash("This quiz is closed.", "error")
        return redirect(url_for("unit_page", uid=uid))
    now = time.time()
    if not att:
        db().execute("INSERT OR IGNORE INTO quiz_attempts (user_id, unit_id, started_at) VALUES (?,?,?)", (me["id"], uid, now))
        db().commit()
        att = db().execute("SELECT * FROM quiz_attempts WHERE user_id = ? AND unit_id = ?", (me["id"], uid)).fetchone()
    limit = unit["quiz_minutes"] * 60
    if request.method == "POST":
        answers = {}
        for qi in range(len(unit["quiz"])):
            v = request.form.get(f"q{qi}")
            if v is not None and v.isdigit():
                answers[str(qi)] = int(v)
        score = sum(1 for qi, q in enumerate(unit["quiz"]) if answers.get(str(qi)) == q["answer"])
        late = 1 if now > att["started_at"] + limit + QUIZ_GRACE_SECONDS else 0
        cur = db().execute("""UPDATE quiz_attempts SET submitted_at = ?, answers = ?, score = ?, total = ?, late = ?
                              WHERE id = ? AND submitted_at IS NULL""",
                           (now, json.dumps(answers), score, len(unit["quiz"]), late, att["id"]))
        db().commit()
        if cur.rowcount:
            flash(f"Quiz submitted. You scored {score} out of {len(unit['quiz'])}.", "ok")
        return redirect(url_for("quiz_result", uid=uid))
    remaining = max(0, int(att["started_at"] + limit - now))
    return render_template("quiz.html", unit=unit, order=quiz_order(me["id"], unit), remaining=remaining)


@app.route("/unit/<uid>/quiz/result")
@login_required
def quiz_result(uid):
    unit, status = need_unit(uid)
    me = current_user()
    att = db().execute("SELECT * FROM quiz_attempts WHERE user_id = ? AND unit_id = ?", (me["id"], uid)).fetchone()
    if not att or not att["submitted_at"]:
        return redirect(url_for("unit_page", uid=uid))
    show = status == "closed"
    return render_template("quiz_review.html", unit=unit, order=quiz_order(me["id"], unit),
                           answers=json.loads(att["answers"] or "{}"), attempt=att, preview=False, show_answers=show)


@app.route("/unit/<uid>/problem/<pid>")
@login_required
def problem_page(uid, pid):
    unit, status = need_unit(uid)
    problem = get_problem(uid, pid)
    if not problem:
        abort(404)
    me = current_user()
    last = db().execute("""SELECT * FROM submissions WHERE user_id = ? AND unit_id = ? AND problem_id = ?
                           ORDER BY id DESC LIMIT 1""", (me["id"], uid, pid)).fetchone()
    history = db().execute("""SELECT id, passed, total, created_at FROM submissions WHERE user_id = ? AND unit_id = ?
                              AND problem_id = ? ORDER BY id DESC LIMIT 20""", (me["id"], uid, pid)).fetchall()
    idx = [p["id"] for p in unit["problems"]].index(pid)
    nxt = unit["problems"][idx + 1] if idx + 1 < len(unit["problems"]) else None
    return render_template("problem.html", unit=unit, problem=problem, status=status,
                           code=last["code"] if last else problem["starter"], last=last, history=history,
                           samples=problem["tests"][:problem.get("samples", 1)], nxt=nxt,
                           best=unit_summary(me["id"])[uid]["best"][pid])


@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    me = current_user()
    fields = [] if me["is_admin"] else PROFILE_FIELDS
    values = get_profile(me["id"])
    name = me["full_name"]
    if request.method == "POST":
        name = " ".join(request.form.get("full_name", "").split())
        new, errors = parse_form(fields, request.form)
        values = new
        if len(name) < 2:
            errors.insert(0, "Please enter your full name.")
        for e in errors:
            flash(e, "error")
        if not errors:
            db().execute("UPDATE users SET full_name = ? WHERE id = ?", (name, me["id"]))
            if not me["is_admin"]:
                save_profile(me["id"], new)
            db().commit()
            flash("Your details are saved.", "ok")
            return redirect(url_for("profile") if me["is_admin"] else url_for("home"))
    return render_template("profile.html", fields=fields, values=values, full_name=name)


@app.route("/feedback", methods=["GET", "POST"])
@login_required
def feedback():
    me = current_user()
    if me["is_admin"]:
        return redirect(url_for("admin_feedback"))
    if settings()["feedback_open"] != "1":
        return render_template("message.html", title="Feedback is not open",
                               text="Your tutor will open the feedback form at the end of the course."), 403
    values, submitted = get_feedback(me["id"])
    if request.method == "POST":
        values, errors = parse_form(FEEDBACK_FIELDS, request.form)
        for e in errors:
            flash(e, "error")
        if not errors:
            db().execute("INSERT INTO feedback (user_id, data, submitted_at) VALUES (?,?,?) ON CONFLICT(user_id) DO UPDATE "
                         "SET data = excluded.data, submitted_at = excluded.submitted_at", (me["id"], json.dumps(values), time.time()))
            db().commit()
            flash("Thank you for your feedback!", "ok")
            return redirect(url_for("home"))
    return render_template("feedback.html", fields=FEEDBACK_FIELDS, values=values, submitted=submitted, rating_labels=RATING_LABELS)


@app.route("/certificate", methods=["GET", "POST"])
@login_required
def certificate():
    me = current_user()
    if me["is_admin"]:
        return redirect(url_for("admin_certificates"))
    st = settings()
    if st["cert_open"] != "1":
        return render_template("message.html", title="Certificates are not ready yet",
                               text="Your tutor will turn on certificates at the end of the course."), 403
    cert = certificate_for(me, st)
    if not cert:
        text = "Submit the Final Test quiz to get your certificate."
        if final_attempt(me["id"]):
            text = f"You need at least {st['cert_min']}% in the Final Test quiz. Please talk to your tutor."
        return render_template("message.html", title="No certificate yet", text=text), 403
    if request.method == "POST" and claim_cert_download(me["id"], cert["name"]):
        resp = app.make_response(render_template("certificate.html", certs=[cert], st=st, back=url_for("home"), once=True))
        resp.headers["Cache-Control"] = "no-store"
        return resp
    d = cert_download(me["id"])
    if d and d["locked"]:
        return render_template("message.html", title="You have already downloaded your certificate",
                               text=f"It was opened on {fmt_time(d['last_at'])}. "
                                    "If you need it again, please ask your tutor to unlock it."), 403
    return render_template("certificate_get.html", cert=cert)


@app.route("/playground")
@login_required
def playground():
    return render_template("playground.html")


@app.route("/api/run", methods=["POST"])
@login_required
def api_run():
    data = request.get_json(silent=True) or {}
    code = str(data.get("code", ""))[:50000]
    stdin = str(data.get("stdin", ""))[:20000]
    r = run_code(code, stdin)
    return jsonify(stdout=r["stdout"], stderr=r["stderr"], timed_out=r["timed_out"])


@app.route("/api/submit/<uid>/<pid>", methods=["POST"])
@login_required
def api_submit(uid, pid):
    unit = UNIT_BY_ID.get(uid)
    problem = get_problem(uid, pid)
    if not unit or not problem:
        abort(404)
    me = current_user()
    if not me["is_admin"] and unit_status(uid) != "open":
        return jsonify(error="This day is closed - submissions are no longer accepted."), 403
    code = str((request.get_json(silent=True) or {}).get("code", ""))[:50000]
    if not code.strip():
        return jsonify(error="Your code is empty."), 400
    passed, total, details = grade(code, problem)
    if not me["is_admin"]:
        db().execute("""INSERT INTO submissions (user_id, unit_id, problem_id, code, passed, total, details, created_at)
                        VALUES (?,?,?,?,?,?,?,?)""", (me["id"], uid, pid, code, passed, total, json.dumps(details), time.time()))
        db().commit()
    return jsonify(passed=passed, total=total, details=details)

# ------------------------------------------------------------------ tutor pages


@app.route("/admin")
@admin_required
def admin_home():
    students = db().execute("SELECT COUNT(*) FROM users WHERE is_admin = 0 AND approved = 1").fetchone()[0]
    quiz_counts = {r["unit_id"]: r["n"] for r in db().execute(
        "SELECT unit_id, COUNT(*) AS n FROM quiz_attempts WHERE submitted_at IS NOT NULL GROUP BY unit_id")}
    sub_counts = {r["unit_id"]: r["n"] for r in db().execute(
        "SELECT unit_id, COUNT(DISTINCT user_id) AS n FROM submissions GROUP BY unit_id")}
    return render_template("admin_home.html", statuses=unit_statuses(), students=students,
                           quiz_counts=quiz_counts, sub_counts=sub_counts)


@app.route("/admin/unit/<uid>/status", methods=["POST"])
@admin_required
def admin_set_status(uid):
    st = request.form.get("status")
    if uid not in UNIT_BY_ID or st not in STATUSES:
        abort(400)
    db().execute("INSERT INTO unit_status (unit_id, status) VALUES (?, ?) ON CONFLICT(unit_id) DO UPDATE SET status = excluded.status", (uid, st))
    db().commit()
    flash(f"{UNIT_BY_ID[uid]['title']} is now {st}.", "ok")
    return redirect(url_for("admin_home"))


def _gen_password():
    alphabet = "abcdefghjkmnpqrstuvwxyz23456789"
    return "".join(secrets.choice(alphabet) for _ in range(6))


@app.route("/admin/students", methods=["GET", "POST"])
@admin_required
def admin_students():
    created, problems = [], []
    if request.method == "POST":
        for n, line in enumerate(request.form.get("lines", "").splitlines(), 1):
            if not line.strip():
                continue
            parts = [p.strip() for p in line.split(",")]
            username = parts[0]
            name = parts[1] if len(parts) > 1 and parts[1] else username
            pw = parts[2] if len(parts) > 2 and parts[2] else _gen_password()
            if not re.fullmatch(r"[A-Za-z0-9_.-]{2,30}", username):
                problems.append(f"Line {n}: '{username}' is not a valid username (letters, numbers, . _ - only)")
                continue
            try:
                db().execute("INSERT INTO users (username, full_name, password_hash, created_at) VALUES (?,?,?,?)",
                             (username, name, generate_password_hash(pw), time.time()))
                created.append({"username": username, "name": name, "password": pw})
            except sqlite3.IntegrityError:
                problems.append(f"Line {n}: username '{username}' already exists")
        db().commit()
    students = db().execute("SELECT * FROM users WHERE is_admin = 0 AND approved = 1 ORDER BY username").fetchall()
    pending = db().execute("SELECT * FROM users WHERE is_admin = 0 AND approved = 0 ORDER BY created_at").fetchall()
    profiles = {u["id"]: get_profile(u["id"]) for u in list(students) + list(pending)}
    return render_template("admin_students.html", students=students, pending=pending, created=created, profiles=profiles,
                           problems=problems, st=settings(),
                           signup_url=request.url_root.rstrip("/") + url_for("register"))


@app.route("/admin/signup", methods=["POST"])
@admin_required
def admin_signup_settings():
    action = request.form.get("action")
    if action == "save":
        set_setting("signup_open", "1" if request.form.get("signup_open") else "0")
        set_setting("signup_approval", "1" if request.form.get("signup_approval") else "0")
        set_setting("join_code", re.sub(r"\s+", "", request.form.get("join_code", ""))[:30])
        flash("Sign-up settings saved.", "ok")
    elif action == "newcode":
        set_setting("join_code", "".join(secrets.choice("ABCDEFGHJKMNPQRSTUVWXYZ23456789") for _ in range(6)))
        flash("New class code created.", "ok")
    db().commit()
    return redirect(url_for("admin_students"))


@app.route("/admin/students/<int:sid>/approve", methods=["POST"])
@admin_required
def admin_approve_student(sid):
    db().execute("UPDATE users SET approved = 1 WHERE id = ? AND is_admin = 0", (sid,))
    db().commit()
    flash("Student approved - they can sign in now.", "ok")
    return redirect(url_for("admin_students"))


@app.route("/admin/students/approve-all", methods=["POST"])
@admin_required
def admin_approve_all():
    n = db().execute("UPDATE users SET approved = 1 WHERE approved = 0 AND is_admin = 0").rowcount
    db().commit()
    flash(f"{n} student(s) approved.", "ok")
    return redirect(url_for("admin_students"))


@app.route("/admin/students/<int:sid>/reset", methods=["POST"])
@admin_required
def admin_reset_password(sid):
    pw = _gen_password()
    cur = db().execute("UPDATE users SET password_hash = ? WHERE id = ? AND is_admin = 0", (generate_password_hash(pw), sid))
    db().commit()
    if cur.rowcount:
        u = db().execute("SELECT username FROM users WHERE id = ?", (sid,)).fetchone()
        flash(Markup(f"New password for <b>{escape(u['username'])}</b>: <code class='pw'>{pw}</code>"), "ok")
    return redirect(request.referrer or url_for("admin_students"))


@app.route("/admin/students/<int:sid>/delete", methods=["POST"])
@admin_required
def admin_delete_student(sid):
    db().execute("DELETE FROM submissions WHERE user_id = ?", (sid,))
    db().execute("DELETE FROM quiz_attempts WHERE user_id = ?", (sid,))
    db().execute("DELETE FROM profiles WHERE user_id = ?", (sid,))
    db().execute("DELETE FROM feedback WHERE user_id = ?", (sid,))
    db().execute("DELETE FROM cert_downloads WHERE user_id = ?", (sid,))
    db().execute("DELETE FROM users WHERE id = ? AND is_admin = 0", (sid,))
    db().commit()
    flash("Student deleted.", "ok")
    return redirect(url_for("admin_students"))


@app.route("/admin/students/<int:sid>/quiz/<uid>/reset", methods=["POST"])
@admin_required
def admin_reset_quiz(sid, uid):
    db().execute("DELETE FROM quiz_attempts WHERE user_id = ? AND unit_id = ?", (sid, uid))
    db().commit()
    flash("Quiz attempt removed - the student can take this quiz again.", "ok")
    return redirect(url_for("admin_student", sid=sid))


def _results_rows():
    students = db().execute("SELECT * FROM users WHERE is_admin = 0 AND approved = 1 ORDER BY username").fetchall()
    rows = []
    for s in students:
        summ = unit_summary(s["id"])
        tq = sum(v["quiz_score"] or 0 for v in summ.values())
        ts = sum(v["solved"] for v in summ.values())
        rows.append({"s": s, "summary": summ, "quiz_total": tq, "solved_total": ts})
    return rows


@app.route("/admin/results")
@admin_required
def admin_results():
    max_quiz = sum(len(u["quiz"]) for u in UNITS)
    max_prob = sum(len(u["problems"]) for u in UNITS)
    return render_template("admin_results.html", rows=_results_rows(), statuses=unit_statuses(),
                           max_quiz=max_quiz, max_prob=max_prob)


@app.route("/admin/results.csv")
@admin_required
def admin_results_csv():
    buf = io.StringIO()
    w = csv.writer(buf)
    head = ["Username", "Name"]
    for u in UNITS:
        label = f"Day {u['day']}" if u["day"] else u["title"]
        head += [f"{label} quiz (/{len(u['quiz'])})", f"{label} problems solved (/{len(u['problems'])})"]
    head += ["Total quiz", "Total problems solved"]
    w.writerow(head)
    for r in _results_rows():
        line = [r["s"]["username"], r["s"]["full_name"]]
        for u in UNITS:
            v = r["summary"][u["id"]]
            line += ["" if v["quiz_score"] is None else v["quiz_score"], v["solved"]]
        line += [r["quiz_total"], r["solved_total"]]
        w.writerow(line)
    return Response(buf.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": f"attachment; filename=python_class_results_{datetime.now():%Y%m%d}.csv"})


@app.route("/admin/student/<int:sid>")
@admin_required
def admin_student(sid):
    s = db().execute("SELECT * FROM users WHERE id = ? AND is_admin = 0", (sid,)).fetchone()
    if not s:
        abort(404)
    subs = db().execute("""SELECT id, unit_id, problem_id, passed, total, created_at FROM submissions
                           WHERE user_id = ? ORDER BY id DESC LIMIT 200""", (sid,)).fetchall()
    fb, fb_at = get_feedback(sid)
    return render_template("admin_student.html", s=s, summary=unit_summary(sid), atts=quiz_attempts(sid), subs=subs,
                           profile=get_profile(sid), pfields=PROFILE_FIELDS, fb=fb, fb_at=fb_at, ffields=FEEDBACK_FIELDS)


@app.route("/admin/student/<int:sid>/quiz/<uid>")
@admin_required
def admin_student_quiz(sid, uid):
    unit = UNIT_BY_ID.get(uid) or abort(404)
    s = db().execute("SELECT * FROM users WHERE id = ?", (sid,)).fetchone() or abort(404)
    att = db().execute("SELECT * FROM quiz_attempts WHERE user_id = ? AND unit_id = ?", (sid, uid)).fetchone()
    if not att or not att["submitted_at"]:
        abort(404)
    return render_template("quiz_review.html", unit=unit, order=list(range(len(unit["quiz"]))),
                           answers=json.loads(att["answers"] or "{}"), attempt=att, preview=False,
                           show_answers=True, student=s)


@app.route("/admin/submission/<int:sub_id>")
@admin_required
def admin_submission(sub_id):
    sub = db().execute("SELECT * FROM submissions WHERE id = ?", (sub_id,)).fetchone() or abort(404)
    s = db().execute("SELECT * FROM users WHERE id = ?", (sub["user_id"],)).fetchone()
    problem = get_problem(sub["unit_id"], sub["problem_id"])
    return render_template("admin_submission.html", sub=sub, s=s, problem=problem, unit=UNIT_BY_ID.get(sub["unit_id"]),
                           details=json.loads(sub["details"] or "[]"))


@app.route("/admin/unit/<uid>/problem/<pid>/submissions")
@admin_required
def admin_problem_subs(uid, pid):
    unit = UNIT_BY_ID.get(uid) or abort(404)
    problem = get_problem(uid, pid) or abort(404)
    rows = db().execute("""
        SELECT u.id AS uid, u.username, u.full_name, s.id AS sub_id, s.passed, s.total, s.created_at,
               (SELECT COUNT(*) FROM submissions x WHERE x.user_id = u.id AND x.unit_id = ? AND x.problem_id = ?) AS attempts,
               (SELECT MAX(passed) FROM submissions x WHERE x.user_id = u.id AND x.unit_id = ? AND x.problem_id = ?) AS best
        FROM users u LEFT JOIN submissions s ON s.id = (
            SELECT id FROM submissions y WHERE y.user_id = u.id AND y.unit_id = ? AND y.problem_id = ? ORDER BY id DESC LIMIT 1)
        WHERE u.is_admin = 0 AND u.approved = 1 ORDER BY u.username""", (uid, pid, uid, pid, uid, pid)).fetchall()
    return render_template("admin_problem_subs.html", unit=unit, problem=problem, rows=rows)


@app.route("/admin/certificates", methods=["GET", "POST"])
@admin_required
def admin_certificates():
    if request.method == "POST":
        if request.form.get("action") == "toggle":
            on = request.form.get("open") == "1"
            set_setting("cert_open", "1" if on else "0")
            flash("Certificates are now " + ("on." if on else "off."), "ok")
        else:
            new = {k: " ".join(request.form.get(k, "").split())[:n]
                   for k, n in (("cert_course", 80), ("cert_org", 60), ("cert_tutor", 60), ("cert_tutor2", 60))}
            pct = request.form.get("cert_min", "").strip()
            if not all(v for k, v in new.items() if k != "cert_tutor2"):
                flash("Please fill in the course, class and tutor names.", "error")
            elif not re.fullmatch(r"[0-9]{1,3}", pct) or int(pct) > 100:
                flash("Minimum score: please enter a whole number from 0 to 100.", "error")
            else:
                for k, v in new.items():
                    set_setting(k, v)
                set_setting("cert_min", int(pct))
                flash("Certificate settings saved.", "ok")
        db().commit()
        return redirect(url_for("admin_certificates"))
    st = settings()
    students = db().execute("SELECT * FROM users WHERE is_admin = 0 AND approved = 1 ORDER BY full_name").fetchall()
    rows = [{"s": s, "att": final_attempt(s["id"]), "cert": certificate_for(s, st), "dl": cert_download(s["id"])}
            for s in students]
    return render_template("admin_certificates.html", st=st, rows=rows, ready=sum(1 for r in rows if r["cert"]))


@app.route("/admin/student/<int:sid>/certificate/unlock", methods=["POST"])
@admin_required
def admin_certificate_unlock(sid):
    cur = db().execute("UPDATE cert_downloads SET locked = 0 WHERE user_id = ?", (sid,))
    db().commit()
    if cur.rowcount:
        flash("Unlocked - the student can download the certificate one more time.", "ok")
    return redirect(url_for("admin_certificates"))


@app.route("/admin/certificates/sample")
@admin_required
def admin_certificate_sample():
    d = datetime.now()
    cert = {"name": "Student Name", "date": f"{d.day} {d:%B %Y}", "number": f"PY-{d.year}-0000"}
    return render_template("certificate.html", certs=[cert], st=settings(), sample=True, back=url_for("admin_certificates"))


@app.route("/admin/certificates/print")
@admin_required
def admin_certificates_print():
    st = settings()
    students = db().execute("SELECT * FROM users WHERE is_admin = 0 AND approved = 1 ORDER BY full_name").fetchall()
    certs = [c for c in (certificate_for(s, st) for s in students) if c]
    if not certs:
        flash("No student has earned a certificate yet.", "error")
        return redirect(url_for("admin_certificates"))
    return render_template("certificate.html", certs=certs, st=st, back=url_for("admin_certificates"))


@app.route("/admin/student/<int:sid>/certificate")
@admin_required
def admin_certificate(sid):
    s = db().execute("SELECT * FROM users WHERE id = ? AND is_admin = 0", (sid,)).fetchone() or abort(404)
    st = settings()
    cert = certificate_for(s, st) or abort(404)
    return render_template("certificate.html", certs=[cert], st=st, back=url_for("admin_certificates"))


@app.route("/admin/feedback", methods=["GET", "POST"])
@admin_required
def admin_feedback():
    if request.method == "POST":
        set_setting("feedback_open", "1" if request.form.get("open") == "1" else "0")
        db().commit()
        flash("Feedback form is now " + ("open" if request.form.get("open") == "1" else "closed") + ".", "ok")
        return redirect(url_for("admin_feedback"))
    rows = db().execute("""SELECT f.data, f.submitted_at, u.id, u.username, u.full_name FROM feedback f
                           JOIN users u ON u.id = f.user_id ORDER BY f.submitted_at DESC""").fetchall()
    responses = [{"u": r, "data": json.loads(r["data"]), "at": r["submitted_at"]} for r in rows]
    summary = []
    for f in FEEDBACK_FIELDS:
        vals = [x["data"].get(f["name"]) for x in responses if x["data"].get(f["name"])]
        if f["kind"] == "rating":
            nums = [int(v) for v in vals]
            summary.append({"f": f, "avg": (sum(nums) / len(nums)) if nums else None, "n": len(nums),
                            "counts": {k: nums.count(k) for k in range(5, 0, -1)}})
        elif f["kind"] == "choice":
            summary.append({"f": f, "n": len(vals), "counts": {o: vals.count(o) for o in f["options"]}})
    total = db().execute("SELECT COUNT(*) FROM users WHERE is_admin = 0 AND approved = 1").fetchone()[0]
    return render_template("admin_feedback.html", responses=responses, summary=summary, total=total,
                           fields=FEEDBACK_FIELDS, is_open=settings()["feedback_open"] == "1", rating_labels=RATING_LABELS)


@app.route("/admin/feedback.csv")
@admin_required
def admin_feedback_csv():
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["Username", "Name", "Submitted"] + [f["label"] for f in FEEDBACK_FIELDS])
    for r in db().execute("""SELECT f.data, f.submitted_at, u.username, u.full_name FROM feedback f
                             JOIN users u ON u.id = f.user_id ORDER BY u.username"""):
        d = json.loads(r["data"])
        w.writerow([r["username"], r["full_name"], fmt_time(r["submitted_at"])] + [d.get(f["name"], "") for f in FEEDBACK_FIELDS])
    return Response(buf.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": f"attachment; filename=course_feedback_{datetime.now():%Y%m%d}.csv"})


@app.route("/admin/students.csv")
@admin_required
def admin_students_csv():
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["Username", "Name", "Approved", "Joined"] + [f["label"] for f in PROFILE_FIELDS])
    for u in db().execute("SELECT * FROM users WHERE is_admin = 0 ORDER BY username").fetchall():
        p = get_profile(u["id"])
        w.writerow([u["username"], u["full_name"], "Yes" if u["approved"] else "Pending", fmt_time(u["created_at"])]
                   + [p.get(f["name"], "") for f in PROFILE_FIELDS])
    return Response(buf.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": f"attachment; filename=students_{datetime.now():%Y%m%d}.csv"})


@app.errorhandler(403)
def forbidden(_e):
    return render_template("message.html", title="Not allowed", text="This page is for the tutor only."), 403


@app.errorhandler(404)
def not_found(_e):
    return render_template("message.html", title="Not found", text="That page does not exist."), 404


init_db()


def _lan_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("10.255.255.255", 1))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except OSError:
        return "127.0.0.1"


if __name__ == "__main__":
    port = 5000
    if "--port" in sys.argv:
        port = int(sys.argv[sys.argv.index("--port") + 1])
    print("\n  Python Class site is running.")
    print(f"  On this computer:   http://localhost:{port}")
    print(f"  Students (same Wi-Fi/LAN): http://{_lan_ip()}:{port}")
    print("  Press Ctrl+C to stop.\n")
    try:
        from waitress import serve
        serve(app, host=os.environ.get("PYCLASS_HOST", "0.0.0.0"), port=port, threads=16)
    except ImportError:
        print("  (Tip: 'pip install waitress' for a faster, more reliable server.)\n")
        app.run(host=os.environ.get("PYCLASS_HOST", "0.0.0.0"), port=port, threaded=True)
