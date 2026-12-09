"""Security event & user audit trail logging."""
from datetime import datetime, timezone
from flask import request
from app.config import LOGS_DIR
from app.database import get_db


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def client_ip() -> str:
    # Only trust direct remote_addr unless behind explicit trusted proxy
    return (request.remote_addr or "127.0.0.1")[:64]


def record_security_event(
    severity: str,
    event_type: str,
    detail: str,
    username: str = "",
    blocked: bool = False,
) -> None:
    now = utc_now_iso()
    ip = client_ip()
    path = (request.path or "")[:200]
    method = (request.method or "")[:16]
    try:
        db = get_db()
        db.execute(
            """
            INSERT INTO security_events
            (severity, event_type, ip_address, username, path, method, detail, blocked, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (severity, event_type, ip, username[:80], path, method, detail[:500], int(blocked), now),
        )
        db.commit()
    except Exception:
        pass

    try:
        LOGS_DIR.mkdir(parents=True, exist_ok=True)
        log_file = LOGS_DIR / "security.log"
        line = f"[{now}] {severity} {event_type} ip={ip} user={username or '-'} {method} {path} blocked={int(blocked)} :: {detail[:300]}\n"
        with log_file.open("a", encoding="utf-8") as fh:
            fh.write(line)
    except Exception:
        pass


def record_audit(
    user_id: int | None,
    username: str,
    role: str,
    action: str,
    target: str,
    details: str,
) -> None:
    now = utc_now_iso()
    ip = client_ip()
    db = get_db()
    db.execute(
        """
        INSERT INTO audit_logs
        (user_id, username, role, action, target, details, ip_address, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (user_id, username[:80], role[:32], action[:64], target[:120], details[:500], ip, now),
    )
    db.commit()
