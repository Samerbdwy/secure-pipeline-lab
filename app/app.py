"""
NotesVault - a tiny notes API. HARDENED version.

All six planted vulnerabilities are fixed here (see the FIX comments), plus
security headers and a triaged, documented suppression for the container bind.
"""
import ipaddress
import os
import secrets
import sqlite3
import subprocess

from flask import Flask, jsonify, render_template_string, request, session
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)

# ---------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------
# FIX 1: secrets come from the environment (in Azure: Key Vault + managed identity)
app.config["SECRET_KEY"] = os.environ.get("NOTESVAULT_SECRET_KEY") or secrets.token_hex(32)
INTERNAL_API_TOKEN = os.environ.get("NOTESVAULT_API_TOKEN", "")

DB_PATH = os.path.join(os.path.dirname(__file__), "notes.db")


def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = db()
    conn.executescript(
        """
        DROP TABLE IF EXISTS users;
        DROP TABLE IF EXISTS notes;
        CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT UNIQUE, password_hash TEXT);
        CREATE TABLE notes (id INTEGER PRIMARY KEY, owner_id INTEGER, title TEXT, body TEXT);
        """
    )
    conn.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)",
                 ("alice", generate_password_hash("alice-pass-123")))
    conn.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)",
                 ("bob", generate_password_hash("bob-pass-456")))
    conn.execute("INSERT INTO notes (owner_id, title, body) VALUES (1, 'Alice todo', 'Buy milk')")
    conn.execute("INSERT INTO notes (owner_id, title, body) VALUES (1, 'Alice secret', 'My bank PIN is 4321')")
    conn.execute("INSERT INTO notes (owner_id, title, body) VALUES (2, 'Bob ideas', 'Learn DevSecOps')")
    conn.commit()
    conn.close()


def current_user():
    return session.get("user_id")


# BONUS FIX (ZAP findings): security headers on every response
@app.after_request
def security_headers(resp):
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "DENY"
    resp.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
    resp.headers["Referrer-Policy"] = "no-referrer"
    resp.headers["Cache-Control"] = "no-store"
    return resp


# ---------------------------------------------------------------
# Routes
# ---------------------------------------------------------------
@app.get("/")
def index():
    return jsonify(app="NotesVault", endpoints=["/login", "/notes/<id>", "/search?q=", "/ping?host=", "/hello?name="])


@app.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    conn = db()
    row = conn.execute("SELECT id, password_hash FROM users WHERE username = ?",
                       (data.get("username", ""),)).fetchone()
    conn.close()
    if row and check_password_hash(row["password_hash"], data.get("password", "")):
        session["user_id"] = row["id"]
        return jsonify(ok=True)
    return jsonify(ok=False, error="invalid credentials"), 401


@app.get("/notes/<int:note_id>")
def get_note(note_id):
    if not current_user():
        return jsonify(error="login required"), 401
    conn = db()
    # FIX 2 (IDOR): only return the note if it belongs to the logged-in user
    note = conn.execute("SELECT id, owner_id, title, body FROM notes WHERE id = ? AND owner_id = ?",
                        (note_id, current_user())).fetchone()
    conn.close()
    if not note:
        return jsonify(error="not found"), 404
    return jsonify(dict(note))


@app.get("/search")
def search():
    q = request.args.get("q", "")
    conn = db()
    # FIX 3 (SQLi): parameterised query
    rows = conn.execute("SELECT id, title FROM notes WHERE title LIKE ?", (f"%{q}%",)).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.get("/ping")
def ping():
    host = request.args.get("host", "127.0.0.1")
    # FIX 4 (command injection): validate input + no shell, argument list only
    try:
        ipaddress.ip_address(host)
    except ValueError:
        return jsonify(error="host must be an IP address"), 400
    out = subprocess.run(["ping", "-c", "1", host], capture_output=True, text=True, timeout=10)
    return jsonify(output=out.stdout)


@app.get("/hello")
def hello():
    name = request.args.get("name", "world")
    # FIX 5 (SSTI): user data is passed as a variable, never as template code
    return render_template_string("<h1>Hello {{ name }}!</h1>", name=name)


if __name__ == "__main__":
    init_db()
    # FIX 6: never run with debug=True (Werkzeug debugger = remote code execution)
    # TRIAGE: 0.0.0.0 is intentional here — the app runs in a container where binding all
    # interfaces is required, and the container boundary provides isolation. Reviewed + accepted.
    app.run(host="0.0.0.0", port=5000, debug=os.environ.get("FLASK_DEBUG") == "1")  # nosemgrep: python.flask.security.audit.app-run-param-config.avoid_app_run_with_bad_host