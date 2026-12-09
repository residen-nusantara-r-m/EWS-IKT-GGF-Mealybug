"""Request validation for authentication and user management."""
import re
from typing import Dict, List, Tuple
from app.config import Config
from app.http.middleware.security_shield import sanitize_text


USERNAME_RE = re.compile(r"^[a-zA-Z0-9_.-]{3,32}$")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_login_payload(data: Dict) -> Tuple[bool, Dict, List[str]]:
    errors: List[str] = []
    identifier = sanitize_text(data.get("identifier", ""), 120)
    password = str(data.get("password", "") or "")
    remember = bool(data.get("remember"))
    if not identifier:
        errors.append("Username atau email wajib diisi.")
    if not password or len(password) > 128:
        errors.append("Password wajib diisi (maks 128 karakter).")
    return (len(errors) == 0), {"identifier": identifier, "password": password, "remember": remember}, errors


def validate_create_user(data: Dict) -> Tuple[bool, Dict, List[str]]:
    errors: List[str] = []
    username = sanitize_text(data.get("username", ""), 32).lower()
    email = sanitize_text(data.get("email", ""), 120).lower()
    full_name = sanitize_text(data.get("full_name", ""), 100)
    role = sanitize_text(data.get("role", ""), 20).lower()
    pg_scope = sanitize_text(data.get("pg_scope", "ALL"), 20)
    password = str(data.get("password", "") or "")

    if not USERNAME_RE.match(username):
        errors.append("Username harus 3–32 karakter (huruf, angka, _, ., -).")
    if not EMAIL_RE.match(email):
        errors.append("Format email tidak valid.")
    if len(full_name) < 2:
        errors.append("Nama lengkap minimal 2 karakter.")
    if role not in Config.ALLOWED_ROLES:
        errors.append("Role harus admin, pengamat, atau supervisor.")
    if pg_scope not in ("ALL",) + Config.ALLOWED_PGS:
        pg_scope = "ALL"
    if len(password) < 8 or not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
        errors.append("Password minimal 8 karakter dan mengandung huruf serta angka.")

    return (len(errors) == 0), {
        "username": username,
        "email": email,
        "full_name": full_name,
        "role": role,
        "pg_scope": pg_scope,
        "password": password,
    }, errors
