"""Location Geo coordinates model."""
from app.database import get_db
from app.http.middleware.audit_trail import utc_now_iso


def list_locations(pg: str = "ALL", search: str = "", limit: int = 200):
    db = get_db()
    clauses = []
    params = []
    if pg and pg != "ALL":
        clauses.append("pg = ?")
        params.append(pg)
    if search:
        clauses.append("(lower(block) LIKE ? OR lower(region) LIKE ?)")
        params.extend([f"%{search.lower()}%", f"%{search.lower()}%"])
    where_sql = ("WHERE " + " AND ".join(clauses)) if clauses else ""
    params.append(limit)
    rows = db.execute(
        f"SELECT * FROM location_geo {where_sql} ORDER BY pg, block LIMIT ?",
        params,
    ).fetchall()
    return [dict(r) for r in rows]


def update_location_coords(loc_id: int, lat: float, lng: float, coord_source: str, updated_by: str) -> bool:
    db = get_db()
    cur = db.execute(
        """
        UPDATE location_geo
        SET lat = ?, lng = ?, coord_source = ?, updated_by = ?, updated_at = ?
        WHERE id = ?
        """,
        (lat, lng, coord_source, updated_by, utc_now_iso(), loc_id),
    )
    db.commit()
    return cur.rowcount > 0
