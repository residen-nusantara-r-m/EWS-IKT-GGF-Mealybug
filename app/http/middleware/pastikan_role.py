"""Role-Based Access Control (RBAC) & Server-Side Session Verification."""
from datetime import datetime, timedelta, timezone
from functools import wraps
from flask import g, jsonify, redirect, request, session, url_for
from app.config import Config
from app.database import get_db
from app.http.middleware.audit_trail import record_security_event, utc_now_iso


def load_authenticated_user():
    """Load current user from session & verify server-side session token + idle timeout."""
    g.current_user = None
    token = session.get("session_token")
    user_id = session.get("user_id")
    if not token or not user_id:
        return None

    db = get_db()
    row = db.execute(
        """
        SELECT u.id, u.username, u.email, u.full_name, u.role, u.pg_scope, u.is_active,
               s.last_seen_at, s.revoked
        FROM user_sessions s
        JOIN users u ON u.id = s.user_id
        WHERE s.session_token = ? AND s.user_id = ?
        """,
        (token, user_id),
    ).fetchone()

    if not row or row["revoked"] or not row["is_active"]:
        session.clear()
        return None

    # Check idle timeout
    try:
        last_seen = datetime.strptime(row["last_seen_at"], "%Y-%m-%d %H:%M:%S UTC").replace(tzinfo=timezone.utc)
        if datetime.now(timezone.utc) - last_seen > timedelta(minutes=Config.SESSION_IDLE_MINUTES):
            db.execute("UPDATE user_sessions SET revoked = 1 WHERE session_token = ?", (token,))
            db.commit()
            session.clear()
            return None
    except Exception:
        pass

    db.execute("UPDATE user_sessions SET last_seen_at = ? WHERE session_token = ?", (utc_now_iso(), token))
    db.commit()
    g.current_user = dict(row)
    return g.current_user


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        user = load_authenticated_user()
        if not user:
            if request.path.startswith("/api/"):
                return jsonify({"ok": False, "error": "Autentikasi diperlukan."}), 401
            return redirect(url_for("auth.login", next=request.path))
        return view(*args, **kwargs)
    return wrapped


def pastikan_role(*allowed_roles: str):
    """Enforce strict RBAC role access (mirrors EnsureRole/PastikanRole middleware)."""
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            user = load_authenticated_user()
            if not user:
                if request.path.startswith("/api/"):
                    return jsonify({"ok": False, "error": "Autentikasi diperlukan."}), 401
                return redirect(url_for("auth.login", next=request.path))
            if user["role"] not in allowed_roles:
                record_security_event(
                    "WARN",
                    "RBAC_DENIED",
                    f"Role '{user['role']}' attempted unauthorized access to {request.path} (requires {allowed_roles})",
                    username=user["username"],
                    blocked=True,
                )
                if request.path.startswith("/api/"):
                    return jsonify({"ok": False, "error": "Akses ditolak untuk peran Anda."}), 403
                return redirect(url_for("dashboard.index"))
            return view(*args, **kwargs)
        return wrapped
    return decorator
