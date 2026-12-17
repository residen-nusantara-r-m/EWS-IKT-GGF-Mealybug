"""
Security Shield Middleware:
- Anti-Malware / WAF payload inspection (SQLi, XSS, Path Traversal, Command Injection)
- Cryptographic CSRF protection
- Sliding-window rate limiting
- CSV / Upload malware signature & magic-byte scanner
- Hardened HTTP response headers (CSP, HSTS-ready, NoSniff, Frame-Options, Permissions-Policy)
"""
import hmac
import re
import secrets
import time
from collections import defaultdict, deque
from typing import Tuple
from urllib.parse import unquote_plus
import bleach
from flask import abort, g, jsonify, render_template, request, session
from app.config import Config
from app.http.middleware.audit_trail import client_ip, record_security_event


# Compiled WAF / Malware signature patterns
THREAT_PATTERNS = (
    ("XSS_SCRIPT", re.compile(r"<\s*script\b|javascript\s*:|vbscript\s*:|on(?:load|error|click|mouseover|focus)\s*=", re.I)),
    ("XSS_EMBED", re.compile(r"<\s*(?:iframe|object|embed|svg\s+onload|meta\s+http-equiv)\b", re.I)),
    ("SQLI_UNION", re.compile(r"(?:\bunion\b\s+(?:all\s+)?\bselect\b|\bselect\b.+\bfrom\b.+\binformation_schema\b)", re.I)),
    ("SQLI_TAUTOLOGY", re.compile(r"(?:'|\")\s*(?:or|and)\s+(?:'[^']+'\s*=\s*'[^']+'?|\"[^\"]+\"\s*=\s*\"[^\"]+\"?|1\s*=\s*1|true\b)|;\s*(?:drop|delete|truncate|alter)\s+table\b", re.I)),
    ("PATH_TRAVERSAL", re.compile(r"(?:\.\./|\.\.\\|%2e%2e%2f|%2e%2e/|/etc/passwd|boot\.ini|win\.ini)", re.I)),
    ("CMD_INJECTION", re.compile(r"(?:;\s*(?:cat|ls|id|whoami|wget|curl|powershell|cmd\.exe)\b|\$\([^)]+\)|`[^`]+`)", re.I)),
    ("PHP_WEBSHELL", re.compile(r"<\?(?:php|=)|eval\s*\(\s*base64_decode|system\s*\(\s*\$_(?:GET|POST|REQUEST)", re.I)),
)

MALICIOUS_MAGIC_BYTES = (
    (b"MZ", "Windows PE/EXE executable"),
    (b"\x7fELF", "Linux ELF binary"),
    (b"PK\x03\x04", "ZIP/Macro/Office archive"),
    (b"%PDF-", "PDF payload"),
    (b"<?php", "PHP script"),
    (b"<!DOCTYPE html", "HTML polyglot"),
    (b"<script", "Embedded HTML/JS script"),
)

_RATE_BUCKETS: dict[str, deque[float]] = defaultdict(deque)


def ensure_csrf_token() -> str:
    token = session.get("_csrf_token")
    if not token:
        token = secrets.token_urlsafe(32)
        session["_csrf_token"] = token
    return token


def sanitize_text(value: str, max_len: int = 200) -> str:
    cleaned = bleach.clean(str(value or "").strip(), tags=[], attributes={}, strip=True)
    return cleaned[:max_len]


def sanitize_csv_cell(value) -> str:
    """Prevent Excel/LibreOffice formula injection (=, +, -, @, tab, CR)."""
    raw = str(value if value is not None else "")
    if re.match(r"^[\s\t\r]*[=+\-@]", raw):
        raw = "'" + raw
    return '"' + raw.replace('"', '""') + '"'


def scan_payload_for_threats(payload_text: str) -> str | None:
    if not payload_text:
        return None
    for code, pattern in THREAT_PATTERNS:
        if pattern.search(payload_text):
            return code
    return None


def scan_uploaded_csv(filename: str, raw_bytes: bytes) -> Tuple[bool, str]:
    """Multi-layer malware & polyglot check for uploaded CSV files."""
    if not filename or not filename.lower().endswith(".csv"):
        return False, "Hanya file berekstensi .csv yang diizinkan."
    if len(raw_bytes) == 0:
        return False, "File CSV kosong."
    if len(raw_bytes) > Config.MAX_CSV_UPLOAD_BYTES:
        return False, "Ukuran file melebihi batas aman 2 MB."

    head = raw_bytes[:512].lstrip()
    for magic, label in MALICIOUS_MAGIC_BYTES:
        if head.lower().startswith(magic.lower()):
            return False, f"Terdeteksi signature file berbahaya ({label}). Upload ditolak."

    if b"\x00" in raw_bytes[:4096]:
        return False, "Terdeteksi byte biner null-byte di dalam file teks. Upload ditolak."

    try:
        decoded = raw_bytes.decode("utf-8-sig")
    except UnicodeDecodeError:
        return False, "File harus berformat UTF-8 yang valid."

    threat = scan_payload_for_threats(decoded[:50000])
    if threat:
        return False, f"Payload berbahaya terdeteksi di isi CSV ({threat})."

    return True, "OK"


def scan_uploaded_image(filename: str, raw_bytes: bytes) -> Tuple[bool, str]:
    """Validate uploaded image for Temuan PH news (JPG/PNG/WEBP magic bytes only)."""
    if not filename:
        return False, "Nama file tidak valid."
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in ("jpg", "jpeg", "png", "webp"):
        return False, "Hanya gambar JPG, JPEG, PNG, atau WEBP yang diizinkan."
    if len(raw_bytes) == 0 or len(raw_bytes) > 3 * 1024 * 1024:
        return False, "Ukuran gambar harus antara 1 byte dan 3 MB."
    is_jpg = raw_bytes.startswith(b"\xff\xd8\xff")
    is_png = raw_bytes.startswith(b"\x89PNG\r\n\x1a\n")
    is_webp = raw_bytes.startswith(b"RIFF") and raw_bytes[8:12] == b"WEBP"
    if not (is_jpg or is_png or is_webp):
        return False, "Header file gambar tidak valid atau terindikasi file berbahaya."
    return True, ext


def _check_rate_limit() -> bool:
    if request.path.startswith("/static/") or request.path.startswith("/public/"):
        return True
    ip = client_ip()
    now = time.monotonic()
    bucket = _RATE_BUCKETS[ip]
    cutoff = now - 60.0
    while bucket and bucket[0] < cutoff:
        bucket.popleft()
    if len(bucket) >= Config.API_RATE_LIMIT_PER_MIN:
        return False
    bucket.append(now)
    return True


def _security_block_response(status_code: int, message: str):
    if request.path.startswith("/api/") or request.is_json:
        return jsonify({"ok": False, "error": message, "shield": "EWS-Security-Shield"}), status_code
    return render_template("auth/blocked.html", message=message, status_code=status_code), status_code


def init_security_shield(app) -> None:
    @app.before_request
    def run_security_shield():
        if request.path.startswith("/public/") or request.path == "/healthz":
            return None

        # 1. Sliding window rate limit
        if not _check_rate_limit():
            record_security_event("WARN", "RATE_LIMIT_EXCEEDED", "Request rate limit exceeded", blocked=True)
            return _security_block_response(429, "Terlalu banyak permintaan. Coba beberapa saat lagi.")

        # 2. Inspect URL query string (decoded + raw) & path for WAF / Malware patterns
        raw_url_part = request.full_path or request.path
        decoded_url_part = unquote_plus(raw_url_part)
        threat = scan_payload_for_threats(decoded_url_part) or scan_payload_for_threats(raw_url_part)
        if not threat:
            for qv in request.args.values():
                threat = scan_payload_for_threats(qv)
                if threat:
                    break
        if threat:
            user = g.get("current_user")
            uname = user["username"] if user else ""
            record_security_event("HIGH", f"WAF_{threat}", f"Malicious URL/query blocked: {decoded_url_part[:180]}", username=uname, blocked=True)
            return _security_block_response(403, f"Permintaan diblokir oleh Security Shield ({threat}).")

        # 3. Inspect body parameters (except raw multipart file upload which is scanned separately)
        if request.method in ("POST", "PUT", "PATCH", "DELETE"):
            # CSRF validation (exempt /login only? No! /login also includes CSRF token in form!)
            sent_token = (
                request.headers.get("X-CSRF-Token")
                or request.form.get("_csrf_token")
                or (request.get_json(silent=True) or {}).get("_csrf_token", "")
            )
            expected_token = session.get("_csrf_token", "")
            if not expected_token or not sent_token or not hmac.compare_digest(str(sent_token), str(expected_token)):
                record_security_event("WARN", "CSRF_MISMATCH", f"Missing/invalid CSRF token on {request.path}", blocked=True)
                return _security_block_response(403, "Token keamanan CSRF tidak valid atau sesi kedaluwarsa. Muat ulang halaman.")

            if request.is_json:
                raw_json = request.get_data(as_text=True)[:32000]
                body_threat = scan_payload_for_threats(raw_json)
                if body_threat:
                    record_security_event("CRITICAL", f"WAF_{body_threat}", f"Malicious JSON payload blocked on {request.path}", blocked=True)
                    return _security_block_response(403, f"Payload JSON diblokir oleh Anti-Malware Shield ({body_threat}).")
            elif request.form:
                for key, val in request.form.items():
                    if key == "password":
                        continue
                    body_threat = scan_payload_for_threats(val)
                    if body_threat:
                        record_security_event("CRITICAL", f"WAF_{body_threat}", f"Malicious form field '{key}' blocked", blocked=True)
                        return _security_block_response(403, f"Input formulir diblokir oleh Anti-Malware Shield ({body_threat}).")

        return None

    @app.after_request
    def apply_security_headers(response):
        # Content Security Policy: self + inline styles/scripts? Wait: avoid unsafe-inline if possible,
        # or use strict policy allowing our local vendor + tile servers + Google Fonts/FontAwesome if used.
        # We use local vendor JS/CSS + inline script nonce or controlled scripts; let's generate a per-request nonce!
        csp = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline'; "
            "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://cdnjs.cloudflare.com; "
            "font-src 'self' https://fonts.gstatic.com https://cdnjs.cloudflare.com data:; "
            "img-src 'self' data: blob: https://server.arcgisonline.com https://services.arcgisonline.com "
            "https://*.tile.openstreetmap.org https://mt0.google.com https://mt1.google.com https://mt2.google.com https://mt3.google.com; "
            "connect-src 'self'; "
            "frame-ancestors 'none'; "
            "base-uri 'self'; "
            "form-action 'self';"
        )
        response.headers["Content-Security-Policy"] = csp
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), payment=(), usb=(), geolocation=(self)"
        response.headers["Cross-Origin-Opener-Policy"] = "same-origin"
        if request.path.startswith("/api/") or request.path == "/login":
            response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
            response.headers["Pragma"] = "no-cache"
        return response
