"""CampusKey — Flask + SQLite backend (teaching project, not production).

Run:
    python3 -m pip install -r requirements.txt
    python3 app.py

Then open http://127.0.0.1:5000

Why your name was not showing before
------------------------------------
The original pure-HTML/CSS prototype does not read form input, store users,
or create a session. Its dashboard used hardcoded sample text ("Alex
Morgan"). This backend fixes that by storing the name you sign up with and
rendering ``{{ user['name'] }}`` / ``{{ first_name }}`` from the signed-in
account. JavaScript/CSS alone cannot do this; a server + database + session
are required.

Security features in this demo
------------------------------
* Passwords are hashed with Werkzeug (PBKDF2-SHA256; scrypt when the
  platform's hashlib supports it — this Python does not, so we pick PBKDF2).
* Parameterized SQL only (no string-built queries); SQL injection blocked.
* CSRF token on every POST (hmac.compare_digest).
* Session cookie HttpOnly, SameSite=Lax, Secure when HTTPS=1.
* Dashboard requires a signed-in user; server-side session expiry.
* Generic login errors; dummy hash for unknown email (timing).
* Session cleared on login/logout (anti session-fixation).
* Security headers + CSP; HTML no-store; static assets cached safely.
* 64 KB request cap; input length limits.

Still a teaching project, not a production identity provider. Needs HTTPS,
rate limiting, email verification, password reset, 2FA, monitoring, etc.
"""

from __future__ import annotations

import hmac
import os
import re
import secrets
import sqlite3
from datetime import datetime, timedelta, timezone
from functools import wraps

from flask import (
    Flask,
    abort,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

# ---------------------------------------------------------------------------
# Paths, limits
# ---------------------------------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# DATABASE_PATH lets a host point SQLite at a mounted disk.
DATABASE = os.environ.get("DATABASE_PATH") or os.path.join(BASE_DIR, "campuskey.db")
SECRET_FILE = os.path.join(BASE_DIR, ".secret_key")

MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 128
MAX_NAME_LENGTH = 80
MAX_EMAIL_LENGTH = 254

# Deliberately simple: something@something.tld, no spaces, no second "@".
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")

SESSION_LIFETIME = timedelta(minutes=30)
REMEMBER_LIFETIME = timedelta(days=30)

# Static assets (CSS/JS) can be cached; HTML is no-store. No hashed filenames,
# so use a conservative hour rather than forever.
STATIC_MAX_AGE = 60 * 60

# Werkzeug's default is scrypt, but not every Python's hashlib has scrypt
# (e.g. this macOS Python 3.9). PBKDF2-SHA256 is a secure, widely supported
# fallback. check_password_hash reads the method from the stored hash.
PASSWORD_HASH_METHOD = os.environ.get("PASSWORD_HASH_METHOD", "pbkdf2:sha256")


def load_secret_key() -> str:
    """SECRET_KEY env, else a random key saved in .secret_key (mode 600)."""
    env_key = os.environ.get("SECRET_KEY")
    if env_key:
        return env_key

    if os.path.exists(SECRET_FILE):
        with open(SECRET_FILE, encoding="utf-8") as file:
            key = file.read().strip()
        if key:
            return key

    key = secrets.token_hex(32)
    with open(SECRET_FILE, "w", encoding="utf-8") as file:
        file.write(key)
    os.chmod(SECRET_FILE, 0o600)
    return key


# ---------------------------------------------------------------------------
# App configuration
# ---------------------------------------------------------------------------

app = Flask(__name__, template_folder="templates", static_folder="static")
app.config.update(
    SECRET_KEY=load_secret_key(),
    SESSION_COOKIE_NAME="campuskey_session",
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("HTTPS", "0") == "1",
    PERMANENT_SESSION_LIFETIME=REMEMBER_LIFETIME,
    SESSION_REFRESH_EACH_REQUEST=True,
    MAX_CONTENT_LENGTH=64 * 1024,
    SEND_FILE_MAX_AGE_DEFAULT=STATIC_MAX_AGE,
    TEMPLATES_AUTO_RELOAD=False,
)

# Hash of a password nobody uses; checked for unknown emails to reduce
# account-existence timing differences.
DUMMY_HASH = generate_password_hash("this-is-not-a-real-password", method=PASSWORD_HASH_METHOD)

# ---------------------------------------------------------------------------
# Database helpers
# ---------------------------------------------------------------------------

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT    NOT NULL,
    email         TEXT    NOT NULL UNIQUE,
    password_hash TEXT    NOT NULL,
    created_at    TEXT    NOT NULL
);
"""

# Unique email also gets an explicit index name; UNIQUE already creates one,
# IF NOT EXISTS makes this harmless.
EMAIL_INDEX = "CREATE UNIQUE INDEX IF NOT EXISTS idx_users_email ON users(email);"


def init_db() -> None:
    """Create table/index if needed; tune SQLite for a small local app."""
    db_dir = os.path.dirname(DATABASE)
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)
    with sqlite3.connect(DATABASE) as db:
        db.execute("PRAGMA journal_mode=WAL;")
        db.execute("PRAGMA synchronous=NORMAL;")
        db.execute(SCHEMA)
        db.execute(EMAIL_INDEX)


def get_db() -> sqlite3.Connection:
    """One SQLite connection per request; reuse within the request."""
    if "db" not in g:
        db = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON;")
        db.execute("PRAGMA busy_timeout=5000;")
        db.execute("PRAGMA temp_store=MEMORY;")
        db.execute("PRAGMA cache_size=-8000;")  # ~8 MiB page cache
        g.db = db
    return g.db


@app.teardown_appcontext
def close_db(exception: BaseException | None = None) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------


def validate_signup(name: str, email: str, password: str) -> list[str]:
    """Return friendly problems; empty list means all good."""
    errors: list[str] = []

    if not name:
        errors.append("Name is required.")
    elif len(name) > MAX_NAME_LENGTH:
        errors.append(f"Name must be {MAX_NAME_LENGTH} characters or fewer.")

    if not email:
        errors.append("Email is required.")
    elif len(email) > MAX_EMAIL_LENGTH:
        errors.append("That email address is too long.")
    elif not EMAIL_PATTERN.match(email):
        errors.append("Please enter a valid email address, for example you@example.com.")

    if not password:
        errors.append("Password is required.")
    elif len(password) < MIN_PASSWORD_LENGTH:
        errors.append(f"Password must be at least {MIN_PASSWORD_LENGTH} characters long.")
    elif len(password) > MAX_PASSWORD_LENGTH:
        errors.append(f"Password must be {MAX_PASSWORD_LENGTH} characters or fewer.")

    return errors


# ---------------------------------------------------------------------------
# Session + CSRF
# ---------------------------------------------------------------------------


def login_required(view):
    """Redirect non-authenticated visitors to login."""

    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please log in to view that page.", "error")
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapped


@app.before_request
def enforce_session_expiry():
    """End a session when its server-side expiry time has passed."""
    if not session.get("user_id"):
        return None

    expires_at = session.get("expires_at")
    if not expires_at:
        session.clear()
        flash("Your session expired. Please log in again.", "error")
        return redirect(url_for("login"))

    try:
        expires = datetime.fromisoformat(expires_at)
    except (TypeError, ValueError):
        session.clear()
        flash("Your session expired. Please log in again.", "error")
        return redirect(url_for("login"))

    if expires <= datetime.now(timezone.utc):
        session.clear()
        flash("Your session expired. Please log in again.", "error")
        return redirect(url_for("login"))

    return None


@app.before_request
def protect_against_csrf():
    """Reject form posts that do not carry this session's CSRF token."""
    if request.method == "POST":
        expected = session.get("_csrf_token", "")
        provided = request.form.get("_csrf_token", "")
        if not expected or not hmac.compare_digest(expected, provided):
            abort(400)


@app.context_processor
def provide_csrf_token():
    """Make csrf_token() available inside every template."""

    def csrf_token() -> str:
        token = session.get("_csrf_token")
        if not token:
            token = secrets.token_urlsafe(32)
            session["_csrf_token"] = token
        return token

    return {"csrf_token": csrf_token}


# ---------------------------------------------------------------------------
# Security headers + caching
# ---------------------------------------------------------------------------


@app.after_request
def add_security_headers(response):
    """Small cheap headers; cache HTML off, static assets briefly."""
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "same-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    response.headers["Cross-Origin-Opener-Policy"] = "same-origin"
    response.headers["Cross-Origin-Resource-Policy"] = "same-origin"
    response.headers["X-DNS-Prefetch-Control"] = "off"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; style-src 'self'; script-src 'self'; "
        "img-src 'self' data:; form-action 'self'; frame-ancestors 'none'; "
        "base-uri 'self'; object-src 'none'"
    )

    if response.mimetype == "text/html":
        response.headers["Cache-Control"] = "no-store"
        response.headers["Vary"] = "Cookie"
    else:
        # Flask already adds max-age for static files; don't mark no-store.
        response.headers.setdefault("Cache-Control", f"public, max-age={STATIC_MAX_AGE}")

    if os.environ.get("HTTPS", "0") == "1":
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"

    return response


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------


@app.get("/")
def index():
    if session.get("user_id"):
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.get("/signup")
def signup():
    if session.get("user_id"):
        return redirect(url_for("dashboard"))
    return render_template("signup.html", form={"name": "", "email": ""}, errors=[])


@app.post("/signup")
def signup_post():
    if session.get("user_id"):
        return redirect(url_for("dashboard"))

    name = " ".join(request.form.get("name", "").split())
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    errors = validate_signup(name, email, password)

    db = get_db()
    if not errors:
        existing = db.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
        if existing:
            errors.append("An account with that email already exists. Try logging in instead.")

    if errors:
        return (
            render_template("signup.html", form={"name": name, "email": email}, errors=errors),
            400,
        )

    try:
        # Parameterized query; values sent separately from SQL text.
        db.execute(
            "INSERT INTO users (name, email, password_hash, created_at) VALUES (?, ?, ?, ?)",
            (name, email, generate_password_hash(password, method=PASSWORD_HASH_METHOD), utc_now()),
        )
        db.commit()
    except sqlite3.IntegrityError:
        return (
            render_template(
                "signup.html",
                form={"name": name, "email": email},
                errors=["An account with that email already exists. Try logging in instead."],
            ),
            400,
        )

    flash("Account created successfully. Please log in.", "success")
    return redirect(url_for("login"))


@app.get("/login")
def login():
    if session.get("user_id"):
        return redirect(url_for("dashboard"))
    return render_template("login.html", form={"email": ""}, errors=[])


@app.post("/login")
def login_post():
    if session.get("user_id"):
        return redirect(url_for("dashboard"))

    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")
    remember = request.form.get("remember") == "on"

    errors: list[str] = []
    if not email:
        errors.append("Email is required.")
    if not password:
        errors.append("Password is required.")
    elif len(password) > MAX_PASSWORD_LENGTH:
        # Avoid making password hashing expensive on huge input.
        errors.append("Invalid email or password. Please try again.")

    user = None
    if not errors:
        db = get_db()
        user = db.execute(
            "SELECT id, name, password_hash FROM users WHERE email = ?", (email,)
        ).fetchone()

        stored_hash = user["password_hash"] if user else DUMMY_HASH
        if not check_password_hash(stored_hash, password) or user is None:
            errors.append("Invalid email or password. Please try again.")

    if errors:
        return render_template("login.html", form={"email": email}, errors=errors), 400

    # Brand-new session after login (prevents session fixation).
    session.clear()
    session["user_id"] = user["id"]
    session["expires_at"] = (
        datetime.now(timezone.utc)
        + (REMEMBER_LIFETIME if remember else SESSION_LIFETIME)
    ).isoformat()
    session.permanent = True

    flash(f"Welcome back, {user['name']}!", "success")
    return redirect(url_for("dashboard"))


@app.get("/dashboard")
@login_required
def dashboard():
    user = get_db().execute(
        "SELECT name, email, created_at FROM users WHERE id = ?", (session["user_id"],)
    ).fetchone()

    if user is None:
        session.clear()
        flash("We could not find your account. Please log in again.", "error")
        return redirect(url_for("login"))

    name_parts = user["name"].split()
    first_name = name_parts[0] if name_parts else "there"
    initials = "".join(part[0] for part in name_parts[:2]).upper() or "?"

    return render_template(
        "dashboard.html",
        user=user,
        first_name=first_name,
        initials=initials,
    )


@app.post("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))


# ---------------------------------------------------------------------------
# Error pages
# ---------------------------------------------------------------------------


@app.errorhandler(400)
def bad_request(error):
    return (
        render_template(
            "error.html",
            code=400,
            title="Bad request",
            message="Your form expired or a security token was missing. Reload and try again.",
        ),
        400,
    )


@app.errorhandler(404)
def not_found(error):
    return (
        render_template("error.html", code=404, title="Page not found", message="We could not find that page."),
        404,
    )


@app.errorhandler(413)
def too_large(error):
    return (
        render_template("error.html", code=413, title="Request too large", message="That submission was too large."),
        413,
    )


@app.errorhandler(500)
def server_error(error):
    return (
        render_template("error.html", code=500, title="Something went wrong", message="Please try again."),
        500,
    )


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

init_db()

if __name__ == "__main__":
    # Debug off unless FLASK_DEBUG=1; never enable debug on a public server.
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(
        host=os.environ.get("HOST", "127.0.0.1"),
        port=int(os.environ.get("PORT", "5000")),
        debug=debug,
    )
