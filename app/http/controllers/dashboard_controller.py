"""Unified Dashboard & API Controller (Charts, Filters, Live Map, Future Trace, CSV Export)."""
import io
from flask import Blueprint, Response, g, jsonify, render_template, request
from app.database import get_db
from app.http.middleware.audit_trail import record_audit
from app.http.middleware.pastikan_role import login_required
from app.http.middleware.security_shield import sanitize_csv_cell
from app.models.observation import build_filter_where, fetch_filtered_observations
from app.services.ews_analytics import compute_dashboard_analytics
from app.services.geo_service import PG_ZONES

dashboard_bp = Blueprint("dashboard", __name__)


def _extract_filters() -> dict:
    return {
        "pg": request.args.get("pg", "ALL"),
        "region": request.args.get("region", "ALL"),
        "age": request.args.get("age", "10 MG"),
        "month": request.args.get("month", "ALL"),
        "ews_status": request.args.get("ews_status", "ALL"),
        "observer": request.args.get("observer", ""),
        "week": request.args.get("week", "ALL"),
        "year": request.args.get("year", "ALL"),
        "division": request.args.get("division", "ALL"),
        "block": request.args.get("block", "ALL"),
        "field_status": request.args.get("field_status", "ALL"),
        "clone": request.args.get("clone", "ALL"),
        "foreman": request.args.get("foreman", "ALL"),
        "date": request.args.get("date", ""),
        "source_type": request.args.get("source_type", "ALL"),
        "q": request.args.get("q", ""),
    }


@dashboard_bp.route("/")
@login_required
def index():
    db = get_db()
    pending_count = db.execute("SELECT COUNT(*) FROM observations WHERE approval_status = 'pending'").fetchone()[0]
    my_rejected = db.execute(
        "SELECT COUNT(*) FROM observations WHERE approval_status = 'rejected' AND submitted_by = ?",
        (g.current_user["id"],),
    ).fetchone()[0]
    max_date_row = db.execute("SELECT MAX(obs_date) FROM observations WHERE approval_status = 'approved'").fetchone()
    last_sync = max_date_row[0] if max_date_row and max_date_row[0] else "2026-11-29"
    return render_template(
        "dashboard/index.html",
        pending_count=pending_count,
        my_rejected=my_rejected,
        last_sync=last_sync,
        pg_zones=PG_ZONES,
    )


@dashboard_bp.route("/api/filters/options")
@login_required
def filter_options():
    pg = request.args.get("pg", "ALL")
    db = get_db()
    where = "WHERE approval_status = 'approved'"
    params = []
    if pg and pg != "ALL":
        where += " AND pg = ?"
        params.append(pg)

    def distinct_vals(col: str):
        rows = db.execute(f"SELECT DISTINCT {col} FROM observations {where} ORDER BY {col}", params).fetchall()
        return [str(r[0]) for r in rows if r[0] is not None and str(r[0]).strip() != ""]

    return jsonify({
        "ok": True,
        "regions": distinct_vals("region_key"),
        "months": distinct_vals("month_key"),
        "weeks": distinct_vals("week_code"),
        "years": distinct_vals("obs_year"),
        "divisions": distinct_vals("div_key"),
        "blocks": distinct_vals("block"),
        "field_statuses": distinct_vals("field_status"),
        "clones": distinct_vals("clone"),
        "foremen": distinct_vals("foreman"),
        "observers": distinct_vals("observer"),
    })


@dashboard_bp.route("/api/dashboard/summary")
@login_required
def api_summary():
    filters = _extract_filters()
    rows = fetch_filtered_observations(filters, include_unapproved=False)
    analytics = compute_dashboard_analytics(rows)
    return jsonify({
        "ok": True,
        "kpis": analytics["kpis"],
        "trend": analytics["trend"],
        "top10": analytics["top10"],
        "pg_summary": analytics["pg_summary"],
        "pg_zones": PG_ZONES,
        "map_markers": analytics["map_markers"],
        "trace_preview": analytics["trace_locations"][:36],
        "total_trace_locations": len(analytics["trace_locations"]),
    })


@dashboard_bp.route("/api/locations/trace")
@login_required
def api_locations_trace():
    filters = _extract_filters()
    block_q = (request.args.get("block_search") or "").strip().lower()
    order = request.args.get("order", "risk")
    rows = fetch_filtered_observations(filters, include_unapproved=False)
    analytics = compute_dashboard_analytics(rows)
    items = analytics["trace_locations"]

    if block_q:
        items = [
            it for it in items
            if block_q in it["block"].lower() or block_q in it["pg"].lower() or block_q in it["region"].lower()
        ]
    if order == "escalation":
        items.sort(key=lambda it: (-it["proj_4w_rate"], -it["slope"]))
    elif order == "location":
        items.sort(key=lambda it: (it["pg"], it["block"]))

    page = max(0, int(request.args.get("page", 0) or 0))
    page_size = min(48, max(6, int(request.args.get("page_size", 12) or 12)))
    total = len(items)
    sliced = items[page * page_size:(page + 1) * page_size]

    return jsonify({
        "ok": True,
        "total": total,
        "page": page,
        "page_size": page_size,
        "items": sliced,
    })


@dashboard_bp.route("/api/observations")
@login_required
def api_observations():
    filters = _extract_filters()
    where_sql, params = build_filter_where(filters, include_unapproved=False)
    order = request.args.get("order", "recent")
    order_sql = "ORDER BY o.rate DESC, o.obs_date DESC" if order == "risk" else "ORDER BY o.obs_date DESC, o.id DESC"
    page = max(0, int(request.args.get("page", 0) or 0))
    page_size = min(100, max(10, int(request.args.get("page_size", 35) or 35)))

    db = get_db()
    total = db.execute(f"SELECT COUNT(*) FROM observations o {where_sql}", params).fetchone()[0]
    rows = db.execute(
        f"""
        SELECT o.*, COALESCE(o.lat, g.lat) AS geo_lat, COALESCE(o.lng, g.lng) AS geo_lng
        FROM observations o
        LEFT JOIN location_geo g ON g.pg = o.pg AND g.block = o.block
        {where_sql}
        {order_sql}
        LIMIT ? OFFSET ?
        """,
        params + [page_size, page * page_size],
    ).fetchall()

    return jsonify({
        "ok": True,
        "total": total,
        "page": page,
        "page_size": page_size,
        "rows": [dict(r) for r in rows],
    })


@dashboard_bp.route("/api/observations/export")
@login_required
def export_csv():
    filters = _extract_filters()
    rows = fetch_filtered_observations(filters, include_unapproved=False)
    headers = [
        "Tanggal", "Umur Buah", "Week", "Bulan", "Tahun", "PG", "Wilayah", "Divisi",
        "Lokasi", "Status Kebun", "Clone", "Mandor", "Pengamat", "Sample", "Jumlah Hand",
        "MB Total", "MB (R)", "% MB", "Status EWS", "Sumber", "Status Approval", "Lat", "Lng",
    ]
    buf = io.StringIO()
    buf.write("\ufeff" + ",".join(sanitize_csv_cell(h) for h in headers) + "\r\n")
    for r in rows:
        line = [
            r["obs_date"], r["age"], r["week_code"], r["month_key"], r["obs_year"],
            r["pg"], r["region"], r["division"], r["block"], r["field_status"],
            r["clone"], r["foreman"], r["observer"], r["samples"], r["hands"],
            r["mb_total"], r["mb"], f"{round(float(r['rate']) * 100, 2)}%",
            r["ews_status"], r["source_type"], r["approval_status"],
            r.get("geo_lat", ""), r.get("geo_lng", ""),
        ]
        buf.write(",".join(sanitize_csv_cell(v) for v in line) + "\r\n")

    record_audit(g.current_user["id"], g.current_user["username"], g.current_user["role"], "EXPORT_CSV", "observations", f"Ekspor {len(rows)} baris")
    return Response(
        buf.getvalue(),
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=EWS_Mealybug_IKT_PG1_PG4.csv"},
    )
