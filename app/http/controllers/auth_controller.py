"""Authentication Controller: Login, Logout, and Session Regeneration."""
import secrets
from flask import Blueprint, g, redirect, render_template, request, session, url_for
from app.database import get_db
from app.http.middleware.audit_trail import client_ip, record_audit, record_security_event, utc_now_iso
from app.http.middleware.pastikan_role import load_authenticated_user
from app.http.middleware.security_shield import ensure_csrf_token
from app.http.requests.auth_request import validate_login_payload
from app.models.user import (
    find_by_identifier,
    is_locked,
    record_failed_login,
    record_successful_login,
    verify_password,
)

auth_bp = Blueprint("auth", __name__)


def _home_for_role(role: str) -> str:
    # All roles start at main interactive dashboard or role workspace
    return url_for("dashboard.index")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    existing = load_authenticated_user()
    if existing:
        return redirect(_home_for_role(existing["role"]))

    ensure_csrf_token()
    error_msg = None

    if request.method == "POST":
        ok, payload, errors = validate_login_payload(request.form)
        if not ok:
            error_msg = errors[0]
            return render_template("auth/login.html", error=error_msg), 400

        user = find_by_identifier(payload["identifier"])
        if not user:
            record_security_event("WARN", "LOGIN_FAILED", f"Unknown identifier '{payload['identifier']}'", username=payload["identifier"], blocked=False)
            return render_template("auth/login.html", error="Username/email atau password salah."), 401

        if not user["is_active"]:
            record_security_event("WARN", "LOGIN_DISABLED_ACCOUNT", "Attempt on disabled account", username=user["username"], blocked=True)
            return render_template("auth/login.html", error="Akun ini sedang dinonaktifkan oleh Admin."), 403

        locked, lock_msg = is_locked(user)
        if locked:
            record_security_event("WARN", "LOGIN_LOCKED_OUT", lock_msg, username=user["username"], blocked=True)
            return render_template("auth/login.html", error=lock_msg), 429

        if not verify_password(user["password_hash"], payload["password"]):
            became_locked = record_failed_login(user["id"], user["failed_attempts"])
            msg = "Terlalu banyak percobaan gagal. Akun dikunci sementara 5 menit." if became_locked else "Username/email atau password salah."
            record_security_event("WARN", "LOGIN_FAILED", "Invalid password", username=user["username"], blocked=became_locked)
            return render_template("auth/login.html", error=msg), 401

        # Successful login: regenerate CSRF & create server-side session token
        record_successful_login(user["id"])
        session.clear()
        new_token = secrets.token_urlsafe(32)
        now = utc_now_iso()
        ua = (request.headers.get("User-Agent") or "unknown")[:200]
        db = get_db()
        db.execute(
            """
            INSERT INTO user_sessions (session_token, user_id, ip_address, user_agent, created_at, last_seen_at, revoked)
            VALUES (?, ?, ?, ?, ?, ?, 0)
            """,
            (new_token, user["id"], client_ip(), ua, now, now),
        )
        db.commit()

        session["session_token"] = new_token
        session["user_id"] = user["id"]
        session["role"] = user["role"]
        session.permanent = payload["remember"]
        ensure_csrf_token()

        record_audit(user["id"], user["username"], user["role"], "LOGIN", "session", "Login berhasil")

        next_url = request.args.get("next", "")
        if next_url and next_url.startswith("/") and not next_url.startswith("//"):
            return redirect(next_url)
        return redirect(_home_for_role(user["role"]))

    return render_template("auth/login.html", error=error_msg)


@auth_bp.route("/logout", methods=["POST"])
def logout():
    token = session.get("session_token")
    user = load_authenticated_user()
    if token:
        db = get_db()
        db.execute("UPDATE user_sessions SET revoked = 1 WHERE session_token = ?", (token,))
        db.commit()
    if user:
        record_audit(user["id"], user["username"], user["role"], "LOGOUT", "session", "Logout pengguna")
    session.clear()
    return redirect(url_for("auth.login"))
