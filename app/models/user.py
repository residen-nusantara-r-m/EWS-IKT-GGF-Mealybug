"""User model with Argon2id password hashing and lockout protection."""
from datetime import datetime, timedelta, timezone
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from app.config import Config
from app.database import get_db
from app.http.middleware.audit_trail import utc_now_iso

_HASHER = PasswordHasher(time_cost=2, memory_cost=65536, parallelism=2)


def hash_password(plain: str) -> str:
    return _HASHER.hash(plain)


def verify_password(stored_hash: str, plain: str) -> bool:
    try:
        return _HASHER.verify(stored_hash, plain)
    except VerifyMismatchError:
        return False
    except Exception:
        return False


def find_by_identifier(identifier: str):
    db = get_db()
    return db.execute(
        "SELECT * FROM users WHERE lower(username) = lower(?) OR lower(email) = lower(?) LIMIT 1",
        (identifier.strip(), identifier.strip()),
    ).fetchone()


def find_by_id(user_id: int):
    db = get_db()
    return db.execute(
        "SELECT id, username, email, full_name, role, pg_scope, is_active, last_login_at, created_at FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()


def list_all_users():
    db = get_db()
    rows = db.execute(
        "SELECT id, username, email, full_name, role, pg_scope, is_active, failed_attempts, locked_until, last_login_at, created_at FROM users ORDER BY id ASC"
    ).fetchall()
    return [dict(r) for r in rows]


def is_locked(user_row) -> Tuple_bool_str if False else tuple:
    locked_until = user_row["locked_until"]
    if not locked_until:
        return False, ""
    try:
        until_dt = datetime.strptime(locked_until, "%Y-%m-%d %H:%M:%S UTC").replace(tzinfo=timezone.utc)
        now = datetime.now(timezone.utc)
        if now < until_dt:
            mins = max(1, int((until_dt - now).total_seconds() // 60) + 1)
            return True, f"Akun terkunci sementara. Coba lagi dalam ~{mins} menit."
    except Exception:
        pass
    return False, ""


def record_failed_login(user_id: int, current_attempts: int) -> bool:
    db = get_db()
    attempts = current_attempts + 1
    locked_until = None
    locked = False
    if attempts >= Config.MAX_LOGIN_ATTEMPTS:
        locked_until = (datetime.now(timezone.utc) + timedelta(minutes=Config.LOGIN_LOCKOUT_MINUTES)).strftime("%Y-%m-%d %H:%M:%S UTC")
        locked = True
    db.execute(
        "UPDATE users SET failed_attempts = ?, locked_until = ? WHERE id = ?",
        (attempts, locked_until, user_id),
    )
    db.commit()
    return locked


def record_successful_login(user_id: int) -> None:
    db = get_db()
    db.execute(
        "UPDATE users SET failed_attempts = 0, locked_until = NULL, last_login_at = ? WHERE id = ?",
        (utc_now_iso(), user_id),
    )
    db.commit()


def create_user(username: str, email: str, full_name: str, role: str, pg_scope: str, password: str) -> int:
    db = get_db()
    cur = db.execute(
        """
        INSERT INTO users (username, email, full_name, role, pg_scope, password_hash, is_active, created_at)
        VALUES (?, ?, ?, ?, ?, ?, 1, ?)
        """,
        (username, email, full_name, role, pg_scope, hash_password(password), utc_now_iso()),
    )
    db.commit()
    return cur.lastrowid
