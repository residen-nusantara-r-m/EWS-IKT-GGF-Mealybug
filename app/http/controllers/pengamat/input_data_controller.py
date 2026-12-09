"""Pengamat (QC Lapangan) Field Observation Input Controller."""
from datetime import date
from flask import Blueprint, g, render_template, request
from app.database import get_db
from app.http.middleware.audit_trail import record_audit
from app.http.middleware.pastikan_role import pastikan_role
from app.http.requests.observation_request import validate_observation_input
from app.models.observation import create_field_observation

pengamat_bp = Blueprint("pengamat", __name__, url_prefix="/pengamat")


def _load_pg_regions():
    db = get_db()
    rows = db.execute(
        "SELECT DISTINCT pg, region FROM observations WHERE region != '' AND region != '#N/A' ORDER BY pg, region"
    ).fetchall()
    mapping = {"PG 1": [], "PG 2": [], "PG 3": [], "PG 4": []}
    for r in rows:
        if r["pg"] in mapping and r["region"] not in mapping[r["pg"]]:
            mapping[r["pg"]].append(r["region"])
    return mapping


@pengamat_bp.route("/input", methods=["GET", "POST"])
@pastikan_role("pengamat", "admin")
def input_data():
    error = None
    success = None
    pg_regions = _load_pg_regions()

    if request.method == "POST":
        ok, cleaned, errors = validate_observation_input(request.form, observer_default=g.current_user["full_name"])
        if not ok:
            error = " ".join(errors)
        else:
            obs_id = create_field_observation(
                cleaned,
                user_id=g.current_user["id"],
                source_type="field_input",
                approval_status="pending",
            )
            record_audit(
                g.current_user["id"], g.current_user["username"], g.current_user["role"],
                "SUBMIT_OBSERVATION", f"obs:{obs_id}",
                f"{cleaned['pg']} {cleaned['block']} ({cleaned['age']}) rate={round(cleaned['rate']*100, 2)}% [{cleaned['ews_status']}]",
            )
            success = (
                f"Pengamatan {cleaned['pg']} · Lokasi {cleaned['block']} ({round(cleaned['rate']*100, 2)}% · {cleaned['ews_status']}) "
                f"berhasil dikirim ke antrian Supervisor untuk ACC."
            )

    return render_template(
        "pengamat/input.html",
        pg_regions=pg_regions,
        today=date.today().isoformat(),
        error=error,
        success=success,
    )
