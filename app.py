
import os
import sqlite3
import time
from datetime import datetime, timezone
from pathlib import Path
from flask import Flask, jsonify, render_template, request, session, redirect, url_for

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "birthday.db"

app = Flask(__name__)
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "Admin@12345")
app.secret_key = os.environ.get(
    "FLASK_SECRET_KEY",
    "change-this-to-a-random-secret-key"
)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024

# Local learning project PIN
BIRTHDAY_PIN = os.environ.get("BIRTHDAY_PIN", "17012022")

# Security settings
MAX_ATTEMPTS = 5
LOCKOUT_SECONDS = 15 * 60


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

        db.execute("""
            CREATE TABLE IF NOT EXISTS pin_lockouts (
                client_key TEXT PRIMARY KEY,
                failed_count INTEGER NOT NULL DEFAULT 0,
                locked_until REAL NOT NULL DEFAULT 0
            )
        """)


@app.get("/")
def home():
    return render_template("index.html")

@app.route("/admin", methods=["GET"])
def admin_dashboard():
    if not session.get("admin_logged_in"):
        return redirect(url_for("admin_login"))

    return render_template("admin.html")


@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        password = request.form.get("password", "")

        if password == ADMIN_PASSWORD:
            session["admin_logged_in"] = True
            return redirect(url_for("admin_dashboard"))

        return render_template(
            "admin_login.html",
            error="Incorrect password. Please try again."
        )

    return render_template("admin_login.html")


@app.route("/admin-logout", methods=["POST"])
def admin_logout():
    session.pop("admin_logged_in", None)
    return redirect(url_for("admin_login"))


@app.post("/api/verify-pin")
def verify_pin():
    data = request.get_json(silent=True) or {}
    pin = str(data.get("pin", ""))

    now = time.time()
    client_key = request.remote_addr or "unknown"

    with get_db() as db:
        row = db.execute(
            """
            SELECT failed_count, locked_until
            FROM pin_lockouts
            WHERE client_key = ?
            """,
            (client_key,),
        ).fetchone()

        failed_count = row["failed_count"] if row else 0
        locked_until = row["locked_until"] if row else 0

        # Reject all PIN attempts while locked
        if locked_until > now:
            remaining = int(locked_until - now) + 1
            return jsonify({
                "success": False,
                "error": "locked",
                "retry_after_seconds": remaining,
            }), 429

        # Reset the counter after the lockout expires
        if locked_until and locked_until <= now:
            failed_count = 0
            locked_until = 0

        success = pin == BIRTHDAY_PIN

        # Record every PIN attempt in SQLite
        db.execute(
            """
            INSERT INTO pin_attempts (attempted_at, successful)
            VALUES (?, ?)
            """,
            (datetime.now(timezone.utc).isoformat(), int(success)),
        )

        if success:
            db.execute(
                """
                INSERT INTO pin_lockouts
                    (client_key, failed_count, locked_until)
                VALUES (?, 0, 0)
                ON CONFLICT(client_key) DO UPDATE SET
                    failed_count = 0,
                    locked_until = 0
                """,
                (client_key,),
            )
            return jsonify({"success": True}), 200

        failed_count += 1

        if failed_count >= MAX_ATTEMPTS:
            locked_until = now + LOCKOUT_SECONDS

        db.execute(
            """
            INSERT INTO pin_lockouts
                (client_key, failed_count, locked_until)
            VALUES (?, ?, ?)
            ON CONFLICT(client_key) DO UPDATE SET
                failed_count = excluded.failed_count,
                locked_until = excluded.locked_until
            """,
            (client_key, failed_count, locked_until),
        )

        if locked_until > now:
            return jsonify({
                "success": False,
                "error": "locked",
                "retry_after_seconds": LOCKOUT_SECONDS,
            }), 429

        return jsonify({
            "success": False,
            "error": "invalid_pin",
            "attempts_remaining": MAX_ATTEMPTS - failed_count,
        }), 401


@app.post("/api/track-page")
def track_page():
    data = request.get_json(silent=True) or {}

    try:
        page_number = int(data.get("page", 0))
    except (TypeError, ValueError):
        return jsonify({
            "ok": False,
            "error": "Invalid page number",
        }), 400

    if not 1 <= page_number <= 30:
        return jsonify({
            "ok": False,
            "error": "Page number out of range",
        }), 400

    with get_db() as db:
        db.execute(
            """
            INSERT INTO page_visits (page_number, visited_at)
            VALUES (?, ?)
            """,
            (page_number, datetime.now(timezone.utc).isoformat()),
        )

    return jsonify({"ok": True})


@app.get("/api/stats")
def stats():
    """Return project statistics stored in SQLite."""

    with get_db() as db:
        attempts = db.execute(
            "SELECT COUNT(*) FROM pin_attempts"
        ).fetchone()[0]

        successful = db.execute(
            "SELECT COUNT(*) FROM pin_attempts WHERE successful = 1"
        ).fetchone()[0]

        visits = db.execute(
            "SELECT COUNT(*) FROM page_visits"
        ).fetchone()[0]

    return jsonify({
        "pin_attempts": attempts,
        "successful_unlocks": successful,
        "page_visits": visits,
    })


init_db()



@app.get("/api/admin-dashboard")
def admin_dashboard_data():
    if not session.get("admin_logged_in"):
        return jsonify({"error": "Unauthorized"}), 401
    with get_db() as db:
        attempts = db.execute(
            "SELECT COUNT(*) FROM pin_attempts"
        ).fetchone()[0]

        successful = db.execute(
            "SELECT COUNT(*) FROM pin_attempts WHERE successful = 1"
        ).fetchone()[0]

        visits = db.execute(
            "SELECT COUNT(*) FROM page_visits"
        ).fetchone()[0]

        recent_attempts = db.execute(
            """
            SELECT attempted_at, successful
            FROM pin_attempts
            ORDER BY id DESC
            LIMIT 10
            """
        ).fetchall()

        recent_visits = db.execute(
            """
            SELECT visited_at, page_number
            FROM page_visits
            ORDER BY id DESC
            LIMIT 10
            """
        ).fetchall()

    activity = []

    for row in recent_attempts:
        activity.append({
            "activity": (
                "Successful PIN unlock"
                if row["successful"]
                else "Failed PIN attempt"
            ),
            "time": row["attempted_at"]
        })

    for row in recent_visits:
        activity.append({
            "activity": f"Page {row['page_number']} visited",
            "time": row["visited_at"]
        })

    activity.sort(
        key=lambda item: item["time"],
        reverse=True
    )

    return jsonify({
        "pin_attempts": attempts,
        "successful_unlocks": successful,
        "page_visits": visits,
        "failed_attempts": attempts - successful,
        "recent_activity": activity[:10]
    })

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
