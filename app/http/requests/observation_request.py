"""Validation and sanitization for Pengamat QC field observation inputs."""
import re
from datetime import datetime
from typing import Dict, List, Tuple
from app.config import Config
from app.http.middleware.security_shield import sanitize_text


MONTH_SHORT_ID = {
    1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "Mei", 6: "Jun",
    7: "Jul", 8: "Agu", 9: "Sep", 10: "Okt", 11: "Nov", 12: "Des",
}


def classify_ews(rate: float) -> str:
    if rate >= 0.05:
        return "Critical"
    if rate >= 0.025:
        return "Mayor"
    return "Minor"


def validate_observation_input(data: Dict, observer_default: str = "") -> Tuple[bool, Dict, List[str]]:
    errors: List[str] = []

    pg = sanitize_text(data.get("pg", ""), 16)
    region = sanitize_text(data.get("region", ""), 40)
    division = sanitize_text(data.get("division", "") or region, 40)
    block = sanitize_text(data.get("block", ""), 40).upper()
    age = sanitize_text(data.get("age", "10 MG"), 12).upper()
    obs_date = sanitize_text(data.get("obs_date", ""), 16)
    foreman = sanitize_text(data.get("foreman", ""), 80)
    field_status = sanitize_text(data.get("field_status", "PSSC"), 24).upper()
    clone = sanitize_text(data.get("clone", "CJ40"), 24).upper()
    observer = sanitize_text(data.get("observer", "") or observer_default, 120)
    field_notes = sanitize_text(data.get("field_notes", ""), 300)
    denom_mode = sanitize_text(data.get("denom_mode", "samples"), 16)

    if pg not in Config.ALLOWED_PGS:
        errors.append("Plantation Group harus PG 1, PG 2, PG 3, atau PG 4.")
    if not block or not re.match(r"^[A-Z0-9][A-Z0-9._-]{1,38}$", block):
        errors.append("Kode lokasi/blok tidak valid (contoh: 413B2-A1 atau 071D4).")
    if age not in Config.ALLOWED_AGES:
        errors.append("Umur buah harus 8 MG, 9 MG, atau 10 MG.")

    try:
        dt = datetime.strptime(obs_date, "%Y-%m-%d")
    except ValueError:
        errors.append("Format tanggal harus YYYY-MM-DD.")
        dt = datetime.now()

    try:
        samples = int(data.get("samples", 0))
        hands = int(data.get("hands", 0) or 0)
        mb_total = int(data.get("mb_total", 0) or 0)
        mb = int(data.get("mb", 0) or 0)
    except (TypeError, ValueError):
        errors.append("Sample, Jumlah Hand, MB Total, dan MB (R) harus berupa angka bulat.")
        samples, hands, mb_total, mb = 0, 0, 0, 0

    if samples < 1 or samples > 5000:
        errors.append("Jumlah Sample tandan harus antara 1 dan 5.000.")
    if hands < 0 or hands > 50000:
        errors.append("Jumlah Hand tidak valid.")
    if mb < 0 or mb_total < 0:
        errors.append("Jumlah MB tidak boleh negatif.")
    if not observer:
        errors.append("Nama pengamat wajib diisi.")

    # Optional GPS coordinates (bounded to Lampung province area if provided)
    lat_val = None
    lng_val = None
    raw_lat = str(data.get("lat", "") or "").strip()
    raw_lng = str(data.get("lng", "") or "").strip()
    if raw_lat and raw_lng:
        try:
            lat_val = round(float(raw_lat), 6)
            lng_val = round(float(raw_lng), 6)
            if not (-6.2 <= lat_val <= -3.5 and 103.5 <= lng_val <= 106.5):
                errors.append("Koordinat GPS di luar wilayah operasional Lampung (-6.2..-3.5, 103.5..106.5).")
        except ValueError:
            errors.append("Koordinat GPS harus berupa angka desimal.")

    # Compute rate & anomaly check
    divisor = hands if (denom_mode == "hands" and hands > 0) else max(samples, 1)
    rate = min(1.0, mb / divisor) if divisor > 0 else 0.0
    anomalies: List[str] = []
    if mb > divisor:
        anomalies.append(f"MB ({mb}) melebihi pembagi ({divisor})")
    if mb_total != mb:
        anomalies.append(f"MB Total Q ({mb_total}) berbeda dengan MB R ({mb})")

    iso_year, iso_week, _ = dt.isocalendar()
    short_yr = str(dt.year)[-2:]
    m_key = f"{MONTH_SHORT_ID[dt.month]}'{short_yr}"

    cleaned = {
        "pg": pg,
        "pg_raw": pg.replace(" ", ""),
        "region": region or "Wilayah Belum Tercatat",
        "region_key": region or "KOSONG",
        "division": division or region or "KOSONG",
        "div_key": division or region or "KOSONG",
        "block": block,
        "age": age,
        "obs_date": obs_date,
        "week_code": f"{iso_week:02d}'{short_yr}",
        "month_label": m_key,
        "month_key": m_key,
        "obs_year": dt.year,
        "foreman": foreman,
        "field_status": field_status or "PSSC",
        "clone": clone or "CJ40",
        "observer": observer,
        "samples": samples,
        "hands": hands if hands > 0 else samples * 8,
        "mb_total": mb_total if mb_total > 0 else mb,
        "mb": mb,
        "rate": round(rate, 6),
        "ews_status": classify_ews(rate),
        "rate_formula": "=R/P" if (denom_mode == "hands" and hands > 0) else "=R/O",
        "field_notes": field_notes,
        "lat": lat_val,
        "lng": lng_val,
        "anomaly_flag": " · ".join(anomalies),
    }
    return (len(errors) == 0), cleaned, errors
