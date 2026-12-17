"""SQLite database connection, schema, and parameterized query helpers."""
import sqlite3
from pathlib import Path
from flask import g
from app.config import Config


SCHEMA_SQL = """
PRAGMA journal_mode = WAL;
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    email TEXT NOT NULL UNIQUE,
    full_name TEXT NOT NULL,
    role TEXT NOT NULL CHECK(role IN ('admin', 'user', 'pengamat', 'supervisor')),
    pg_scope TEXT NOT NULL DEFAULT 'ALL',
    password_hash TEXT NOT NULL,
    is_active INTEGER NOT NULL DEFAULT 1,
    failed_attempts INTEGER NOT NULL DEFAULT 0,
    locked_until TEXT NULL,
    last_login_at TEXT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS user_sessions (
    session_token TEXT PRIMARY KEY,
    user_id INTEGER NOT NULL,
    ip_address TEXT NOT NULL,
    user_agent TEXT NOT NULL,
    created_at TEXT NOT NULL,
    last_seen_at TEXT NOT NULL,
    revoked INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS location_geo (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pg TEXT NOT NULL,
    region TEXT NOT NULL DEFAULT '',
    block TEXT NOT NULL,
    lat REAL NOT NULL,
    lng REAL NOT NULL,
    coord_source TEXT NOT NULL DEFAULT 'PG-Wilayah Georeferenced',
    updated_by TEXT NOT NULL DEFAULT 'system',
    updated_at TEXT NOT NULL,
    UNIQUE(pg, block)
);

CREATE TABLE IF NOT EXISTS observations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    age TEXT NOT NULL,
    obs_date TEXT NOT NULL,
    week_code TEXT NOT NULL,
    month_label TEXT NOT NULL,
    month_key TEXT NOT NULL,
    obs_year INTEGER NOT NULL,
    foreman TEXT NOT NULL DEFAULT '',
    region TEXT NOT NULL DEFAULT '',
    region_key TEXT NOT NULL DEFAULT 'KOSONG',
    division TEXT NOT NULL DEFAULT '',
    div_key TEXT NOT NULL DEFAULT 'KOSONG',
    pg_raw TEXT NOT NULL DEFAULT '',
    pg TEXT NOT NULL,
    block TEXT NOT NULL,
    field_status TEXT NOT NULL DEFAULT '',
    clone TEXT NOT NULL DEFAULT '',
    observer TEXT NOT NULL DEFAULT '',
    samples INTEGER NOT NULL,
    hands INTEGER NOT NULL DEFAULT 0,
    mb_total INTEGER NOT NULL DEFAULT 0,
    mb INTEGER NOT NULL DEFAULT 0,
    rate REAL NOT NULL,
    ews_status TEXT NOT NULL CHECK(ews_status IN ('Minor', 'Mayor', 'Critical')),
    rate_formula TEXT NULL,
    excel_row INTEGER NULL,
    source_type TEXT NOT NULL DEFAULT 'excel_aktual' CHECK(source_type IN ('excel_aktual', 'field_input', 'csv_import')),
    approval_status TEXT NOT NULL DEFAULT 'approved' CHECK(approval_status IN ('pending', 'approved', 'rejected')),
    submitted_by INTEGER NULL,
    reviewed_by INTEGER NULL,
    review_note TEXT NOT NULL DEFAULT '',
    reviewed_at TEXT NULL,
    field_notes TEXT NOT NULL DEFAULT '',
    lat REAL NULL,
    lng REAL NULL,
    anomaly_flag TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (submitted_by) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY (reviewed_by) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS security_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    severity TEXT NOT NULL CHECK(severity IN ('INFO', 'WARN', 'HIGH', 'CRITICAL')),
    event_type TEXT NOT NULL,
    ip_address TEXT NOT NULL,
    username TEXT NOT NULL DEFAULT '',
    path TEXT NOT NULL DEFAULT '',
    method TEXT NOT NULL DEFAULT '',
    detail TEXT NOT NULL,
    blocked INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS audit_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NULL,
    username TEXT NOT NULL,
    role TEXT NOT NULL,
    action TEXT NOT NULL,
    target TEXT NOT NULL,
    details TEXT NOT NULL,
    ip_address TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_obs_pg_date ON observations(pg, obs_date DESC);
CREATE INDEX IF NOT EXISTS idx_obs_approval ON observations(approval_status, obs_date DESC);
CREATE INDEX IF NOT EXISTS idx_obs_block ON observations(pg, block);
CREATE INDEX IF NOT EXISTS idx_obs_age ON observations(age);
CREATE INDEX IF NOT EXISTS idx_obs_ews ON observations(ews_status);
CREATE INDEX IF NOT EXISTS idx_sec_created ON security_events(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_audit_created ON audit_logs(created_at DESC);

CREATE TABLE IF NOT EXISTS sap_mitigasi (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pg TEXT NOT NULL,
    lokasi TEXT NOT NULL,
    aktivitas TEXT NOT NULL,
    m1 INTEGER NOT NULL DEFAULT 0,
    m2 INTEGER NOT NULL DEFAULT 0,
    m3 INTEGER NOT NULL DEFAULT 0,
    m4 INTEGER NOT NULL DEFAULT 0,
    m5 INTEGER NOT NULL DEFAULT 0,
    m6 INTEGER NOT NULL DEFAULT 0,
    m7 INTEGER NOT NULL DEFAULT 0,
    m8 INTEGER NOT NULL DEFAULT 0,
    m9 INTEGER NOT NULL DEFAULT 0,
    m10 INTEGER NOT NULL DEFAULT 0,
    m11 INTEGER NOT NULL DEFAULT 0,
    m12 INTEGER NOT NULL DEFAULT 0,
    jumlah INTEGER NOT NULL DEFAULT 0,
    pct REAL NOT NULL DEFAULT 0.0,
    UNIQUE(pg, lokasi, aktivitas)
);

CREATE TABLE IF NOT EXISTS field_news (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    category TEXT NOT NULL DEFAULT 'Temuan PH',
    pg TEXT NOT NULL DEFAULT 'ALL',
    location_code TEXT NOT NULL DEFAULT '',
    severity TEXT NOT NULL DEFAULT 'Info' CHECK(severity IN ('Info', 'Perhatian', 'Kritis')),
    summary TEXT NOT NULL,
    content TEXT NOT NULL,
    image_path TEXT NOT NULL DEFAULT '',
    author_id INTEGER NULL,
    author_name TEXT NOT NULL DEFAULT 'Admin',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (author_id) REFERENCES users(id) ON DELETE SET NULL
);
"""


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        db_path = Path(Config.DATABASE_PATH)
        db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(db_path), timeout=15.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        g.db = conn
    return g.db


def close_db(exception=None) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db() -> None:
    db_path = Path(Config.DATABASE_PATH)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path), timeout=15.0)
    try:
        conn.executescript(SCHEMA_SQL)
        conn.commit()
    finally:
        conn.close()
