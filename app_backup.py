import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from flask import Flask, jsonify, render_template, request

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "birthday.db"
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024  # API requests are tiny

# For local learning only. For deployment, set BIRTHDAY_PIN as an environment variable.
BIRTHDAY_PIN = os.environ.get("BIRTHDAY_PIN", "17012022")


def get_db():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS pin_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                attempted_at TEXT NOT NULL,
                successful INTEGER NOT NULL
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS page_visits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                page_number INTEGER NOT NULL,
                visited_at TEXT NOT NULL
            )
        """)


@app.get("/")
def home():
    return render_template("index.html")


@app.post("/api/verify-pin")
def verify_pin():
    data = request.get_json(silent=True) or {}
    pin = str(data.get("pin", ""))
    # PIN is checked on the server, not in the browser's JavaScript.
    success = pin == BIRTHDAY_PIN
    with get_db() as db:
        db.execute(
            "INSERT INTO pin_attempts (attempted_at, successful) VALUES (?, ?)",
            (datetime.now(timezone.utc).isoformat(), int(success)),
        )
    return jsonify({"success": success}), (200 if success else 401)


@app.post("/api/track-page")
def track_page():
    data = request.get_json(silent=True) or {}
    try:
        page_number = int(data.get("page", 0))
    except (TypeError, ValueError):
        return jsonify({"ok": False, "error": "Invalid page number"}), 400
    if not 1 <= page_number <= 30:
        return jsonify({"ok": False, "error": "Page number out of range"}), 400
    with get_db() as db:
        db.execute(
            "INSERT INTO page_visits (page_number, visited_at) VALUES (?, ?)",
            (page_number, datetime.now(timezone.utc).isoformat()),
        )
    return jsonify({"ok": True})


@app.get("/api/stats")
def stats():
    """Small demo endpoint to show SQLite-backed project data."""
    with get_db() as db:
        attempts = db.execute("SELECT COUNT(*) FROM pin_attempts").fetchone()[0]
        successful = db.execute("SELECT COUNT(*) FROM pin_attempts WHERE successful = 1").fetchone()[0]
        visits = db.execute("SELECT COUNT(*) FROM page_visits").fetchone()[0]
    return jsonify({"pin_attempts": attempts, "successful_unlocks": successful, "page_visits": visits})


init_db()

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
