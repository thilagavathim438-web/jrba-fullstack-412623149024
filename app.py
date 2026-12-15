
# AI-assisted (ChatGPT), checked by me
import re
import os
import sqlite3
import pricing
from pathlib import Path
from datetime import datetime
from flask import Flask, jsonify, request, g, session
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
app = Flask(__name__)

APP_ENV = os.environ.get("APP_ENV", "development")
SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-secret")

if APP_ENV == "production" and SECRET_KEY == "dev-only-secret":
    raise RuntimeError("SECRET_KEY must be set in production")

app.config["SECRET_KEY"] = SECRET_KEY
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = (APP_ENV == "production")



BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = os.environ.get(
    "DATABASE_PATH", str(BASE_DIR / "arena.db")
)

SEED_PASSWORDS = {
    "nandhini@aadukalam.in": "Staff@2026",
    "arun@example.com": "Arun@2026",
    "divya@example.com": "Divya@2026",
    "farhan@example.com": "Farhan@2026"
}


# 1. Database connection
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db

# AI-assisted (ChatGPT), checked by me

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        user_id = session.get("user_id")

        if not user_id:
            return jsonify({"error": "Login required"}), 401

        user = get_db().execute(
            "SELECT id, name, email, role FROM users WHERE id = ?",
            (user_id,)
        ).fetchone()

        if user is None:
            session.clear()
            return jsonify({"error": "Login required"}), 401

        g.user = user
        return view(*args, **kwargs)

    return wrapped

def staff_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            return jsonify({"error": "Login required"}), 401

        user = get_db().execute(
            "SELECT id, name, email, role FROM users WHERE id = ?",
            (session["user_id"],)
        ).fetchone()

        if user is None:
            session.clear()
            return jsonify({"error": "Login required"}), 401

        if user["role"] != "staff":
            return jsonify({"error": "Staff only"}), 403

        g.user = user
        return view(*args, **kwargs)

    return wrapped

# AI-assisted (ChatGPT), checked by me
@app.route("/api/auth/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"status": "logged out"}), 200


# AI-assisted (ChatGPT), checked by me
@app.route("/api/auth/me", methods=["GET"])
@login_required
def current_user():
    user = g.user

    return jsonify({
        "user": {
            "id": user["id"],
            "name": user["name"],
            "email": user["email"],
            "role": user["role"]
        }
    }), 200

# AI-assisted (ChatGPT), checked by me
@app.route("/api/bookings", methods=["POST"])
@login_required
def create_booking():
    if not request.is_json:
        return jsonify({"error": "Request body must be JSON"}), 400

    data = request.get_json()

    if not isinstance(data, dict):
        data = {}

    details = {}

    court_id = data.get("court_id")
    play_date = data.get("date")
    start_hour = data.get("start_hour")
    hours = data.get("hours")

    if type(court_id) is not int or court_id <= 0:
        details["court_id"] = "Enter a valid court ID"

    if not isinstance(play_date, str):
        details["date"] = "Enter a valid date"
    else:
        try:
            datetime.strptime(play_date, "%Y-%m-%d")
        except ValueError:
            details["date"] = "Enter date in YYYY-MM-DD format"

    if type(start_hour) is not int:
        details["start_hour"] = "Enter a valid start hour"

    if type(hours) is not int:
        details["hours"] = "Enter valid booking hours"

    if details:
        return jsonify({
            "error": "Validation failed",
            "details": details
        }), 400

    slot_error = pricing.check_slot(start_hour, hours)

    if slot_error:
        return jsonify({
            "error": "Validation failed",
            "details": {"slot": slot_error}
        }), 400

    db = get_db()

    court = db.execute(
        "SELECT id, name, price_per_hour FROM courts WHERE id = ? AND is_active = 1",
        (court_id,)
    ).fetchone()

    if court is None:
        return jsonify({"error": "Court not found"}), 404

    clash = db.execute(
        """SELECT id FROM bookings
           WHERE court_id = ? AND play_date = ? AND status = 'booked'
           AND start_hour < ? AND start_hour + hours > ?""",
        (court_id, play_date, start_hour + hours, start_hour)
    ).fetchone()

    if clash:
        return jsonify({"error": "Slot already booked"}), 409

    amount = pricing.quote(
        court["price_per_hour"], play_date, start_hour, hours
    )["total"]

    cursor = db.execute(
        """INSERT INTO bookings
           (user_id, court_id, play_date, start_hour, hours, amount, status)
           VALUES (?, ?, ?, ?, ?, ?, 'booked')""",
        (g.user["id"], court_id, play_date, start_hour, hours, amount)
    )

    db.commit()

    booking_id = cursor.lastrowid

    return jsonify({
        "id": booking_id,
        "user_id": g.user["id"],
        "court_id": court_id,
        "court_name": court["name"],
        "play_date": play_date,
        "start_hour": start_hour,
        "hours": hours,
        "amount": amount,
        "status": "booked"
    }), 201

# AI-assisted (ChatGPT), checked by me
@app.route("/api/bookings/mine", methods=["GET"])
@login_required
def my_bookings():
    bookings = get_db().execute(
        """SELECT b.id, b.user_id, b.court_id, c.name AS court_name,
                  b.play_date, b.start_hour, b.hours, b.amount, b.status
           FROM bookings b
           JOIN courts c ON b.court_id = c.id
           WHERE b.user_id = ?
           ORDER BY b.play_date, b.start_hour""",
        (g.user["id"],)
    ).fetchall()

    return jsonify({
        "count": len(bookings),
        "bookings": [dict(row) for row in bookings]
    }), 200

# AI-assisted (ChatGPT), checked by me
@app.route("/api/bookings/<int:booking_id>/cancel", methods=["POST"])
@login_required
def cancel_booking(booking_id):
    db = get_db()

    booking = db.execute(
        "SELECT * FROM bookings WHERE id = ?",
        (booking_id,)
    ).fetchone()

    if booking is None:
        return jsonify({"error": "Booking not found"}), 404

    if booking["user_id"] != g.user["id"] and g.user["role"] != "staff":
        return jsonify({"error": "Not your booking"}), 403

    if booking["status"] == "cancelled":
        return jsonify({"error": "Booking already cancelled"}), 409

    db.execute(
        "UPDATE bookings SET status = 'cancelled' WHERE id = ?",
        (booking_id,)
    )
    db.commit()

    return jsonify({
        "id": booking["id"],
        "user_id": booking["user_id"],
        "court_id": booking["court_id"],
        "play_date": booking["play_date"],
        "start_hour": booking["start_hour"],
        "hours": booking["hours"],
        "amount": booking["amount"],
        "status": "cancelled"
    }), 200

# AI-assisted (ChatGPT), checked by me
@app.route("/api/admin/bookings", methods=["GET"])
@staff_required
def admin_bookings():
    play_date = request.args.get("date")

    try:
        datetime.strptime(play_date, "%Y-%m-%d")
    except (TypeError, ValueError):
        return jsonify({
            "error": "Validation failed",
            "details": {"date": "Enter a valid date"}
        }), 400

    bookings = get_db().execute(
        """SELECT b.id, b.user_id, b.court_id,
                  c.name AS court_name,
                  u.name AS customer_name,
                  b.play_date, b.start_hour, b.hours,
                  b.amount, b.status
           FROM bookings b
           JOIN courts c ON b.court_id = c.id
           JOIN users u ON b.user_id = u.id
           WHERE b.play_date = ?
           ORDER BY b.court_id, b.start_hour""",
        (play_date,)
    ).fetchall()

    return jsonify({
        "count": len(bookings),
        "bookings": [dict(row) for row in bookings]
    }), 200





# AI-assisted (ChatGPT), checked by me

@app.route("/api/auth/register", methods=["POST"])
def register():
    if not request.is_json:
        return jsonify({"error": "Request body must be JSON"}), 400

    data = request.get_json()
    details = {}

    name = data.get("name")
    email = data.get("email")
    password = data.get("password")

    if not isinstance(name, str) or not 2 <= len(name.strip()) <= 60:
        details["name"] = "Name must be 2 to 60 characters"

    if not isinstance(email, str) or not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+", email.strip()
    ):
        details["email"] = "Enter a valid email"

    if (
        not isinstance(password, str)
        or len(password) < 8
        or not re.search(r"[A-Za-z]", password)
        or not re.search(r"\d", password)
    ):
        details["password"] = "Password must be 8+ characters with a letter and digit"

    if details:
        return jsonify({
            "error": "Validation failed",
            "details": details
        }), 400

    email = email.strip().lower()
    name = name.strip()

    db = get_db()

    existing = db.execute(
        "SELECT id FROM users WHERE email = ?", (email,)
    ).fetchone()

    if existing:
        return jsonify({"error": "Email already registered"}), 409

    cursor = db.execute(
        """INSERT INTO users (name, email, password_hash, role)
           VALUES (?, ?, ?, 'customer')""",
        (name, email, generate_password_hash(password))
    )
    db.commit()

    user_id = cursor.lastrowid

    session.clear()
    session["user_id"] = user_id

    return jsonify({
        "user": {
            "id": user_id,
            "name": name,
            "email": email,
            "role": "customer"
        }
    }), 201

# AI-assisted (ChatGPT), checked by me
@app.route("/api/auth/login", methods=["POST"])
def login():
    if not request.is_json:
        return jsonify({"error": "Request body must be JSON"}), 400

    data = request.get_json()

    if not isinstance(data, dict):
        data = {}

    email = data.get("email")
    password = data.get("password")

    details = {}

    if not isinstance(email, str) or not email.strip():
        details["email"] = "Email is required"

    if not isinstance(password, str) or not password:
        details["password"] = "Password is required"

    if details:
        return jsonify({
            "error": "Validation failed",
            "details": details
        }), 400

    email = email.strip().lower()

    user = get_db().execute(
        "SELECT id, name, email, password_hash, role FROM users WHERE email = ?",
        (email,)
    ).fetchone()

    if user is None or not check_password_hash(user["password_hash"], password):
        return jsonify({"error": "Invalid email or password"}), 401

    session.clear()
    session["user_id"] = user["id"]

    return jsonify({
        "user": {
            "id": user["id"],
            "name": user["name"],
            "email": user["email"],
            "role": user["role"]
        }
    }), 200




@app.teardown_appcontext
def close_db(error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


# 2. Initialize database
def init_db():
    db = sqlite3.connect(DATABASE_PATH)
    db.execute("PRAGMA foreign_keys = ON")

    schema = BASE_DIR / "schema.sql"
    seed = BASE_DIR / "seed.sql"

    db.executescript(schema.read_text(encoding="utf-8"))
    db.executescript(seed.read_text(encoding="utf-8"))

    for email, password in SEED_PASSWORDS.items():
        hashed = generate_password_hash(password)

        db.execute(
            "UPDATE users SET password_hash = ? WHERE email = ?",
            (hashed, email)
        )

    db.commit()
    db.close()


# Initialize only when the database does not exist
if not os.path.exists(DATABASE_PATH):
    init_db()


# 3. Health API
# Initialize only when the database does not exist
if not os.path.exists(DATABASE_PATH):
    init_db()



# AI-assisted (ChatGPT), checked by me
@app.route("/api/quote", methods=["GET"])
def get_quote():
    details = {}

    try:
        court_id = int(request.args.get("court_id", ""))
        if court_id <= 0:
            raise ValueError()
    except (ValueError, TypeError):
        court_id = None
        details["court_id"] = "Enter a valid court ID"

    play_date = request.args.get("date", "")

    try:
        parsed_date = datetime.strptime(play_date, "%Y-%m-%d")
        if parsed_date.strftime("%Y-%m-%d") != play_date:
            raise ValueError()
    except ValueError:
        details["date"] = "Enter date in YYYY-MM-DD format"

    try:
        start_hour = int(request.args.get("start_hour", ""))
    except (ValueError, TypeError):
        start_hour = None
        details["start_hour"] = "Enter a valid start hour"

    try:
        hours = int(request.args.get("hours", ""))
    except (ValueError, TypeError):
        hours = None
        details["hours"] = "Enter valid booking hours"

    if details:
        return jsonify({
            "error": "Validation failed",
            "details": details
        }), 400

    slot_error = pricing.check_slot(start_hour, hours)

    if slot_error:
        return jsonify({
            "error": "Validation failed",
            "details": {"slot": slot_error}
        }), 400

    db = get_db()

    court = db.execute(
        """SELECT id, price_per_hour
           FROM courts
           WHERE id = ? AND is_active = 1""",
        (court_id,)
    ).fetchone()

    if court is None:
        return jsonify({"error": "Court not found"}), 404

    quote = pricing.quote(
        court["price_per_hour"],
        play_date,
        start_hour,
        hours
    )

    return jsonify({
        "court_id": court_id,
        "date": play_date,
        "start_hour": start_hour,
        "hours": hours,
        **quote
    }), 200



# 3. Health API
@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "env": APP_ENV
    }), 200



# 4. Display all active courts
@app.route("/api/courts", methods=["GET"])
def get_courts():
    db = get_db()

    sport = request.args.get("sport")

    if sport:
        courts = db.execute("""
            SELECT id, name, sport, price_per_hour
            FROM courts
            WHERE is_active = 1
            AND lower(sport) = lower(?)
            ORDER BY id
        """, (sport,)).fetchall()
    else:
        courts = db.execute("""
            SELECT id, name, sport, price_per_hour
            FROM courts
            WHERE is_active = 1
            ORDER BY id
        """).fetchall()

    result = [dict(row) for row in courts]

    return jsonify({
        "count": len(result),
        "courts": result
    }), 200


# 5. Display one active court
@app.route("/api/courts/<int:court_id>", methods=["GET"])
def get_court(court_id):
    db = get_db()

    court = db.execute("""
        SELECT id, name, sport, price_per_hour
        FROM courts
        WHERE id = ? AND is_active = 1
    """, (court_id,)).fetchone()

    if court is None:
        return jsonify({"error": "Court not found"}), 404

    return jsonify(dict(court)), 200


# 6. Display available slots
@app.route("/api/courts/<int:court_id>/slots", methods=["GET"])
def get_slots(court_id):
    db = get_db()

    date_text = request.args.get("date", "")

    # Validate date
    try:
        parsed_date = datetime.strptime(date_text, "%Y-%m-%d")
        if parsed_date.strftime("%Y-%m-%d") != date_text:
            raise ValueError()
    except ValueError:
        return jsonify({
            "error": "Validation failed",
            "details": {"date": "Enter a valid YYYY-MM-DD date"}
        }), 400

    # Check active court
    court = db.execute("""
        SELECT id FROM courts
        WHERE id = ? AND is_active = 1
    """, (court_id,)).fetchone()

    if court is None:
        return jsonify({"error": "Court not found"}), 404

    # Get booked time ranges
    bookings = db.execute("""
        SELECT start_hour, hours
        FROM bookings
        WHERE court_id = ?
        AND play_date = ?
        AND status = 'booked'
    """, (court_id, date_text)).fetchall()

    slots = []

    for hour in range(6, 22):
        available = True

        for booking in bookings:
            start = booking["start_hour"]
            end = start + booking["hours"]

            if start <= hour < end:
                available = False
                break

        slots.append({
            "hour": hour,
            "available": available
        })

    return jsonify({
        "court_id": court_id,
        "date": date_text,
        "slots": slots
    }), 200


# 7. JSON error handling
from werkzeug.exceptions import HTTPException

@app.errorhandler(HTTPException)
def handle_http_error(error):
    if error.code == 404:
        return jsonify({"error": "Not found"}), 404

    if error.code == 405:
        return jsonify({"error": "Method not allowed"}), 405

    return jsonify({"error": "Internal server error"}), 500


@app.errorhandler(Exception)
def handle_server_error(error):
    app.logger.exception("Unexpected server error")
    return jsonify({
        "error": "Internal server error"
    }), 500


# 8. Run Flask

@app.route("/")
def home():
    return app.send_static_file("index.html")


if __name__ == "__main__":
    app.run(debug=False)

