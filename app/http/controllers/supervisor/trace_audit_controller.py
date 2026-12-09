"""Supervisor Future Trace & Risk Escalation Controller."""
from flask import render_template, request
from app.http.controllers.supervisor.verifikasi_controller import supervisor_bp
from app.http.middleware.pastikan_role import pastikan_role
from app.models.observation import fetch_filtered_observations
from app.services.ews_analytics import compute_dashboard_analytics


@supervisor_bp.route("/trace")
@pastikan_role("supervisor", "admin", "pengamat")
def trace():
    pg = request.args.get("pg", "ALL")
    age = request.args.get("age", "ALL")
    direction = request.args.get("direction", "ALL")
    rows = fetch_filtered_observations({"pg": pg, "age": age}, include_unapproved=False)
    analytics = compute_dashboard_analytics(rows)
    items = analytics["trace_locations"]
    if direction in ("up", "down", "flat"):
        items = [it for it in items if it["direction_code"] == direction]
    items.sort(key=lambda it: (-it["proj_4w_rate"], -it["peak_rate"]))
    return render_template(
        "supervisor/trace.html",
        items=items[:150],
        total=len(items),
        pg_filter=pg,
        age_filter=age,
        direction_filter=direction,
        kpis=analytics["kpis"],
    )
