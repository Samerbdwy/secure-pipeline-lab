"""
NotesVault - a tiny notes API with DELIBERATELY PLANTED vulnerabilities.

FOR LEARNING ONLY. Run it locally or in CI. Never deploy it to the internet.

There are 6 planted bugs in this file. Find them yourself first,
then check FIXES.md.
"""
import os
import sqlite3
import subprocess

from flask import Flask, jsonify, render_template_string, request, session
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)

# ---------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------
app.config["SECRET_KEY"] = "Zq8vR2mXkP4tLw9sYb3NfH7cJd6GaE1uT5yQ"
INTERNAL_API_TOKEN = "nv_tok_8KfQ2xLmR7pZ4wTb9YcHs3NdJ6vG1aEu"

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
    note = conn.execute("SELECT id, owner_id, title, body FROM notes WHERE id = ?", (note_id,)).fetchone()
    conn.close()
    if not note:
        return jsonify(error="not found"), 404
    return jsonify(dict(note))


@app.get("/search")
def search():
    q = request.args.get("q", "")
    conn = db()
    rows = conn.execute(f"SELECT id, title FROM notes WHERE title LIKE '%{q}%'").fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.get("/ping")
def ping():
    host = request.args.get("host", "127.0.0.1")
    out = subprocess.run("ping -c 1 " + host, shell=True, capture_output=True, text=True, timeout=10)
    return jsonify(output=out.stdout)


@app.get("/hello")
def hello():
    name = request.args.get("name", "world")
    return render_template_string("<h1>Hello " + name + "!</h1>")


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)
