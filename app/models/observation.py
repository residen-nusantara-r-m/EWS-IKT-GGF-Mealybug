"""Observation model for querying, filtering, creating, and verifying QC records."""
from typing import Any, Dict, List, Tuple
from app.database import get_db
from app.http.middleware.audit_trail import utc_now_iso


def build_filter_where(filters: Dict[str, Any], include_unapproved: bool = False) -> Tuple[str, List[Any]]:
    clauses: List[str] = []
    params: List[Any] = []

    if not include_unapproved:
        clauses.append("o.approval_status = 'approved'")
    elif filters.get("approval_status") and filters["approval_status"] != "ALL":
        clauses.append("o.approval_status = ?")
        params.append(filters["approval_status"])

    source_filter = filters.get("source_type", "ALL")
    if source_filter and source_filter != "ALL":
        clauses.append("o.source_type = ?")
        params.append(source_filter)

    simple_map = {
        "pg": "o.pg",
        "age": "o.age",
        "ews_status": "o.ews_status",
        "region": "o.region_key",
        "month": "o.month_key",
        "week": "o.week_code",
        "division": "o.div_key",
        "clone": "o.clone",
        "field_status": "o.field_status",
        "foreman": "o.foreman",
        "block": "o.block",
    }
    for key, col in simple_map.items():
        val = (filters.get(key) or "").strip()
        if val and val != "ALL":
            clauses.append(f"{col} = ?")
            params.append(val)

    obs_year = (filters.get("year") or "").strip()
    if obs_year and obs_year != "ALL":
        try:
            clauses.append("o.obs_year = ?")
            params.append(int(obs_year))
        except ValueError:
            pass

    obs_date = (filters.get("date") or "").strip()
    if obs_date:
        clauses.append("o.obs_date = ?")
        params.append(obs_date)

    date_from = (filters.get("date_from") or "").strip()
    if date_from:
        clauses.append("o.obs_date >= ?")
        params.append(date_from)

    date_to = (filters.get("date_to") or "").strip()
    if date_to:
        clauses.append("o.obs_date <= ?")
        params.append(date_to)

    observer_q = (filters.get("observer") or "").strip()
    if observer_q:
        if observer_q.lower() == "#n/a":
            clauses.append("(o.observer = '' OR o.observer = '#N/A' OR o.observer = '0')")
        else:
            clauses.append("lower(o.observer) LIKE ?")
            params.append(f"%{observer_q.lower()}%")

    search_q = (filters.get("q") or "").strip()
    if search_q:
        like_q = f"%{search_q.lower()}%"
        clauses.append(
            "(lower(o.block) LIKE ? OR lower(o.pg) LIKE ? OR lower(o.region) LIKE ? "
            "OR lower(o.observer) LIKE ? OR lower(o.foreman) LIKE ? OR lower(o.clone) LIKE ?)"
        )
        params.extend([like_q] * 6)

    where_sql = ("WHERE " + " AND ".join(clauses)) if clauses else ""
    return where_sql, params


def fetch_filtered_observations(filters: Dict[str, Any], include_unapproved: bool = False) -> List[Dict[str, Any]]:
    where_sql, params = build_filter_where(filters, include_unapproved=include_unapproved)
    db = get_db()
    rows = db.execute(
        f"""
        SELECT o.*,
               COALESCE(o.lat, g.lat) AS geo_lat,
               COALESCE(o.lng, g.lng) AS geo_lng,
               COALESCE(g.coord_source, 'PG-Wilayah Georeferenced') AS coord_source
        FROM observations o
        LEFT JOIN location_geo g ON g.pg = o.pg AND g.block = o.block
        {where_sql}
        ORDER BY o.obs_date DESC, o.id DESC
        """,
        params,
    ).fetchall()
    return [dict(r) for r in rows]


def create_field_observation(cleaned: Dict[str, Any], user_id: int, source_type: str = "field_input", approval_status: str = "pending") -> int:
    now = utc_now_iso()
    db = get_db()
    cur = db.execute(
        """
        INSERT INTO observations (
            age, obs_date, week_code, month_label, month_key, obs_year,
            foreman, region, region_key, division, div_key, pg_raw, pg, block,
            field_status, clone, observer, samples, hands, mb_total, mb, rate,
            ews_status, rate_formula, excel_row, source_type, approval_status,
            submitted_by, field_notes, lat, lng, anomaly_flag, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, NULL, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            cleaned["age"], cleaned["obs_date"], cleaned["week_code"], cleaned["month_label"],
            cleaned["month_key"], cleaned["obs_year"], cleaned["foreman"], cleaned["region"],
            cleaned["region_key"], cleaned["division"], cleaned["div_key"], cleaned["pg_raw"],
            cleaned["pg"], cleaned["block"], cleaned["field_status"], cleaned["clone"],
            cleaned["observer"], cleaned["samples"], cleaned["hands"], cleaned["mb_total"],
            cleaned["mb"], cleaned["rate"], cleaned["ews_status"], cleaned["rate_formula"],
            source_type, approval_status, user_id, cleaned["field_notes"],
            cleaned["lat"], cleaned["lng"], cleaned["anomaly_flag"], now, now,
        ),
    )
    # If exact GPS lat/lng was attached by Pengamat, update location_geo too if not already GPS Resmi?
    # Keep admin GPS Resmi intact or upsert if location is missing
    if cleaned["lat"] is not None and cleaned["lng"] is not None:
        db.execute(
            """
            INSERT INTO location_geo (pg, region, block, lat, lng, coord_source, updated_by, updated_at)
            VALUES (?, ?, ?, ?, ?, 'GPS Lapangan Pengamat', ?, ?)
            ON CONFLICT(pg, block) DO UPDATE SET
                lat = CASE WHEN coord_source != 'GPS Resmi Admin' THEN excluded.lat ELSE lat END,
                lng = CASE WHEN coord_source != 'GPS Resmi Admin' THEN excluded.lng ELSE lng END,
                coord_source = CASE WHEN coord_source != 'GPS Resmi Admin' THEN excluded.coord_source ELSE coord_source END,
                updated_at = excluded.updated_at
            """,
            (cleaned["pg"], cleaned["region"], cleaned["block"], cleaned["lat"], cleaned["lng"], cleaned["observer"], now),
        )
    db.commit()
    return cur.lastrowid
