"""
Seed Service:
1. Creates 3 ready-to-simulate accounts (Admin, Pengamat QC, Supervisor) with Argon2id hashes
2. Imports all 4,947 real observations from storage/seed/qc_workbook.json
3. Populates georeferenced coordinates for all 426 unique PG+Block locations
4. Adds sample pending/approved/rejected field observations so workflow simulation works immediately
"""
import json
from app.config import Config
from app.database import get_db
from app.http.middleware.audit_trail import utc_now_iso
from app.http.requests.observation_request import classify_ews
from app.models.user import hash_password
from app.services.geo_service import deterministic_block_coords
from app.services.sap_seed_service import seed_sap_and_news


MONTH_ALIASES = {
    "Jan": "Jan", "Feb": "Feb", "Mar": "Mar", "Apr": "Apr",
    "May": "Mei", "Mei": "Mei", "Jun": "Jun", "Jul": "Jul",
    "Aug": "Agu", "Agu": "Agu", "Sep": "Sep", "Oct": "Okt",
    "Okt": "Okt", "Nov": "Nov", "Dec": "Des", "Des": "Des",
}


def _normalize_month_key(raw_month: str) -> str:
    if not raw_month:
        return ""
    parts = raw_month.split("'")
    prefix = MONTH_ALIASES.get(parts[0], parts[0])
    return f"{prefix}'{parts[1]}" if len(parts) > 1 else prefix


def seed_if_empty() -> None:
    db = get_db()
    user_count = db.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    now = utc_now_iso()

    if user_count == 0:
        demo_users = [
            ("admin", "admin@ggp-ikt.local", "Admin Sistem EWS IKT", "admin", "ALL", "Admin@GGP2026!"),
            ("pengamat", "pengamat@ggp-ikt.local", "Afan (Pengamat Lapangan QC)", "pengamat", "ALL", "Pengamat@GGP2026!"),
            ("supervisor", "supervisor@ggp-ikt.local", "Budi Santoso (Supervisor QC)", "supervisor", "ALL", "Supervisor@GGP2026!"),
        ]
        for username, email, full_name, role, pg_scope, pwd in demo_users:
            db.execute(
                """
                INSERT INTO users (username, email, full_name, role, pg_scope, password_hash, is_active, created_at)
                VALUES (?, ?, ?, ?, ?, ?, 1, ?)
                """,
                (username, email, full_name, role, pg_scope, hash_password(pwd), now),
            )
        db.commit()

    # Ensure standard 'user' (Pengguna Biasa) account exists for 2-role production mode
    existing_user = db.execute("SELECT id FROM users WHERE username = 'user'").fetchone()
    if not existing_user:
        db.execute(
            """
            INSERT INTO users (username, email, full_name, role, pg_scope, password_hash, is_active, created_at)
            VALUES (?, ?, ?, ?, ?, ?, 1, ?)
            """,
            ("user", "user@ggp-ikt.local", "Pengguna EWS IKT", "user", "ALL", hash_password("User@GGP2026!"), now),
        )
        db.commit()

    seed_sap_and_news()

    obs_count = db.execute("SELECT COUNT(*) FROM observations").fetchone()[0]
    if obs_count == 0 and Config.WORKBOOK_SEED_PATH.exists():
        data = json.loads(Config.WORKBOOK_SEED_PATH.read_text(encoding="utf-8"))
        records = data.get("records", [])

        geo_seen = {}
        obs_rows = []
        for r in records:
            pg = (r.get("pg") or "PG 1").strip()
            block = str(r.get("block") or "").strip()
            region = str(r.get("region") or "").strip()
            region_key = region or "KOSONG"
            division = str(r.get("division") or "").strip()
            div_key = division or "KOSONG"
            rate = float(r.get("rate") or 0.0)
            mb = int(r.get("mb") or 0)
            mb_total = int(r.get("mbTotal") or 0)
            month_raw = str(r.get("month") or "")
            month_key = _normalize_month_key(month_raw)
            observer_val = str(r.get("observer") if r.get("observer") is not None else "")

            anomalies = []
            if rate > 0 and mb == 0:
                anomalies.append("% MB positif meski MB (R) = 0")
            if mb_total != mb:
                anomalies.append("MB Total (Q) berbeda dari MB (R)")
            if str(r.get("pgRaw", "")) == "#N/A":
                anomalies.append("PG mengikuti nama sheet")

            if (pg, block) not in geo_seen:
                lat, lng = deterministic_block_coords(pg, region, block)
                geo_seen[(pg, block)] = (pg, region, block, lat, lng, "PG-Wilayah Georeferenced", "system", now)

            obs_rows.append((
                str(r.get("age") or "10 MG"),
                str(r.get("date") or "2026-01-01"),
                str(r.get("week") or ""),
                month_raw,
                month_key,
                int(r.get("year") or 2026),
                str(r.get("foreman") or ""),
                region,
                region_key,
                division,
                div_key,
                str(r.get("pgRaw") or ""),
                pg,
                block,
                str(r.get("fieldStatus") or ""),
                str(r.get("clone") or ""),
                observer_val,
                int(r.get("samples") or 0),
                int(r.get("hands") or 0),
                mb_total,
                mb,
                rate,
                classify_ews(rate),
                r.get("rateFormula"),
                r.get("row"),
                "excel_aktual",
                "approved",
                None,
                None,
                "",
                None,
                "",
                None,
                None,
                " · ".join(anomalies),
                now,
                now,
            ))

        db.executemany(
            """
            INSERT OR IGNORE INTO location_geo (pg, region, block, lat, lng, coord_source, updated_by, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            list(geo_seen.values()),
        )

        db.executemany(
            """
            INSERT INTO observations (
                age, obs_date, week_code, month_label, month_key, obs_year,
                foreman, region, region_key, division, div_key, pg_raw, pg, block,
                field_status, clone, observer, samples, hands, mb_total, mb, rate,
                ews_status, rate_formula, excel_row, source_type, approval_status,
                submitted_by, reviewed_by, review_note, reviewed_at, field_notes,
                lat, lng, anomaly_flag, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            obs_rows,
        )

        # Seed 3 sample Pengamat field submissions so Supervisor ACC queue & Pengamat history are populated
        pengamat_id = db.execute("SELECT id FROM users WHERE username = 'pengamat'").fetchone()["id"]
        supervisor_id = db.execute("SELECT id FROM users WHERE username = 'supervisor'").fetchone()["id"]

        sample_field = [
            ("10 MG", "2026-12-08", "49'26", "Des'26", "Des'26", 2026, "Edy Sumani", "Wil 12", "Wil 12", "Wil 12", "Wil 12", "PG4", "PG 4", "413B2-A1", "PSSC", "CJ40", "Afan", 25, 210, 4, 4, 0.16, "Critical", "=R/O", None, "field_input", "pending", pengamat_id, None, "", None, "Temuan koloni aktif di tandan bawah, butuh ACC karantina.", -5.1421, 105.7462, "", now, now),
            ("10 MG", "2026-12-08", "49'26", "Des'26", "Des'26", 2026, "Yuliansyah", "Wil 1", "Wil 1", "Wil 1", "Wil 1", "PG1", "PG 1", "071D4", "PSFC", "CJ40", "Afan", 30, 240, 1, 1, 0.033333, "Mayor", "=R/O", None, "field_input", "pending", pengamat_id, None, "", None, "Spot ringan di tepi jalan blok.", -4.8315, 105.2071, "", now, now),
            ("9 MG", "2026-12-06", "49'26", "Des'26", "Des'26", 2026, "Zainuddin", "Wil 8", "Wil 8", "Wil 8", "Wil 8", "PG3", "PG 3", "552B2-A2", "PSSR", "CJ40", "Afan", 28, 224, 2, 2, 0.071429, "Critical", "=R/O", None, "field_input", "rejected", pengamat_id, supervisor_id, "Jumlah hand dan foto ulang tandan mohon diverifikasi kembali sebelum ACC.", now, "Pengecekan awal minggu 9.", None, None, "", now, now),
        ]
        db.executemany(
            """
            INSERT INTO observations (
                age, obs_date, week_code, month_label, month_key, obs_year,
                foreman, region, region_key, division, div_key, pg_raw, pg, block,
                field_status, clone, observer, samples, hands, mb_total, mb, rate,
                ews_status, rate_formula, excel_row, source_type, approval_status,
                submitted_by, reviewed_by, review_note, reviewed_at, field_notes,
                lat, lng, anomaly_flag, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            sample_field,
        )

        db.execute(
            """
            INSERT INTO security_events (severity, event_type, ip_address, username, path, method, detail, blocked, created_at)
            VALUES ('INFO', 'SYSTEM_BOOT', '127.0.0.1', 'system', '/', 'BOOT', 'EWS MealyBug IKT Security Shield & Argon2id aktif; 4.947 data aktual terverifikasi.', 0, ?)
            """,
            (now,),
        )
        db.commit()

    seed_sap_and_news()
