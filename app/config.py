"""Application security and environment configuration."""
import logging
import os
import secrets
import tempfile
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")
STORAGE_DIR = BASE_DIR / "storage"
IS_VERCEL = os.environ.get("VERCEL") == "1"
RUNTIME_DIR = (
    Path(os.environ.get("EWS_RUNTIME_DIR", str(Path(tempfile.gettempdir()) / "ews-mealybug-ikt")))
    if IS_VERCEL
    else STORAGE_DIR
)
LOGS_DIR = RUNTIME_DIR / "logs"
SEED_DIR = STORAGE_DIR / "seed"


def _load_or_create_secret_key() -> str:
    env_key = os.environ.get("EWS_SECRET_KEY", "").strip()
    if env_key and env_key != "ganti-dengan-random-64-hex-di-produksi":
        return env_key
    if IS_VERCEL:
        logging.getLogger(__name__).warning(
            "EWS_SECRET_KEY is not configured; using a temporary key. "
            "Set EWS_SECRET_KEY in Vercel to keep sessions stable."
        )
        return secrets.token_hex(32)

    STORAGE_DIR.mkdir(parents=True, exist_ok=True)
    key_file = STORAGE_DIR / ".secret_key"
    if key_file.exists():
        return key_file.read_text(encoding="utf-8").strip()
    generated = secrets.token_hex(32)
    key_file.write_text(generated, encoding="utf-8")
    return generated


class Config:
    SECRET_KEY = _load_or_create_secret_key()
    DATABASE_PATH = Path(os.environ.get("DATABASE_PATH", str(RUNTIME_DIR / "ews_mealybug.db")))
    WORKBOOK_SEED_PATH = SEED_DIR / "qc_workbook.json"

    SUPABASE_URL = os.environ.get(
        "SUPABASE_URL",
        os.environ.get("NEXT_PUBLIC_SUPABASE_URL", ""),
    ).strip().rstrip("/")
    SUPABASE_ANON_KEY = os.environ.get(
        "SUPABASE_ANON_KEY",
        os.environ.get("NEXT_PUBLIC_SUPABASE_ANON_KEY", ""),
    ).strip()
    SUPABASE_SERVICE_ROLE_KEY = os.environ.get("SUPABASE_SERVICE_ROLE_KEY", "").strip()

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.environ.get("SESSION_COOKIE_SECURE", "0") == "1"
    SESSION_IDLE_MINUTES = int(os.environ.get("SESSION_IDLE_MINUTES", "60"))

    MAX_LOGIN_ATTEMPTS = int(os.environ.get("MAX_LOGIN_ATTEMPTS", "5"))
    LOGIN_LOCKOUT_MINUTES = int(os.environ.get("LOGIN_LOCKOUT_MINUTES", "5"))
    API_RATE_LIMIT_PER_MIN = int(os.environ.get("API_RATE_LIMIT_PER_MIN", "240"))

    MAX_CONTENT_LENGTH = 4 * 1024 * 1024  # 4 MB max request payload
    MAX_CSV_UPLOAD_BYTES = 2 * 1024 * 1024  # 2 MB max CSV import

    ALLOWED_ROLES = ("admin", "pengamat", "supervisor")
    ALLOWED_PGS = ("PG 1", "PG 2", "PG 3", "PG 4")
    ALLOWED_AGES = ("8 MG", "9 MG", "10 MG")
