"""Security events & audit logs query helpers."""
from app.database import get_db


def list_security_events(limit: int = 80):
    db = get_db()
    rows = db.execute(
        "SELECT * FROM security_events ORDER BY id DESC LIMIT ?",
        (limit,),
    ).fetchall()
    return [dict(r) for r in rows]


def list_audit_logs(limit: int = 80):
    db = get_db()
    rows = db.execute(
        "SELECT * FROM audit_logs ORDER BY id DESC LIMIT ?",
        (limit,),
    ).fetchall()
    return [dict(r) for r in rows]


def security_summary():
    db = get_db()
    blocked_24h = db.execute("SELECT COUNT(*) FROM security_events WHERE blocked = 1").fetchone()[0]
    critical_events = db.execute("SELECT COUNT(*) FROM security_events WHERE severity IN ('HIGH', 'CRITICAL')").fetchone()[0]
    active_sessions = db.execute("SELECT COUNT(*) FROM user_sessions WHERE revoked = 0").fetchone()[0]
    locked_users = db.execute("SELECT COUNT(*) FROM users WHERE locked_until IS NOT NULL").fetchone()[0]
    return {
        "blocked_total": blocked_24h,
        "high_critical_total": critical_events,
        "active_sessions": active_sessions,
        "locked_users": locked_users,
    }
