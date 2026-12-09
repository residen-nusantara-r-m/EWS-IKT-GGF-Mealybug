"""Pengamat History & Revision Resubmission Controller."""
from flask import g, redirect, render_template, request, url_for
from app.database import get_db
from app.http.controllers.pengamat.input_data_controller import _load_pg_regions, pengamat_bp
from app.http.middleware.audit_trail import record_audit, utc_now_iso
from app.http.middleware.pastikan_role import pastikan_role
from app.http.requests.observation_request import validate_observation_input


@pengamat_bp.route("/riwayat", methods=["GET", "POST"])
@pastikan_role("pengamat", "admin")
def riwayat():
    error = None
    success = None
    db = get_db()

    if request.method == "POST":
        obs_id = int(request.form.get("obs_id", 0) or 0)
        existing = db.execute("SELECT * FROM observations WHERE id = ?", (obs_id,)).fetchone()
        if not existing:
            error = "Data pengamatan tidak ditemukan."
        elif g.current_user["role"] != "admin" and existing["submitted_by"] != g.current_user["id"]:
            error = "Anda hanya dapat merevisi pengamatan milik Anda sendiri."
        elif existing["approval_status"] != "rejected":
            error = "Hanya pengamatan berstatus Revisi/Ditolak yang dapat dikirim ulang."
        else:
            ok, cleaned, errors = validate_observation_input(request.form, observer_default=g.current_user["full_name"])
            if not ok:
                error = " ".join(errors)
            else:
                now = utc_now_iso()
                db.execute(
                    """
                    UPDATE observations SET
                        pg = ?, pg_raw = ?, region = ?, region_key = ?, division = ?, div_key = ?,
                        block = ?, age = ?, obs_date = ?, week_code = ?, month_label = ?, month_key = ?,
                        obs_year = ?, foreman = ?, field_status = ?, clone = ?, observer = ?,
                        samples = ?, hands = ?, mb_total = ?, mb = ?, rate = ?, ews_status = ?,
                        rate_formula = ?, field_notes = ?, anomaly_flag = ?,
                        approval_status = 'pending', review_note = '', reviewed_by = NULL, reviewed_at = NULL,
                        updated_at = ?
                    WHERE id = ?
                    """,
                    (
                        cleaned["pg"], cleaned["pg_raw"], cleaned["region"], cleaned["region_key"],
                        cleaned["division"], cleaned["div_key"], cleaned["block"], cleaned["age"],
                        cleaned["obs_date"], cleaned["week_code"], cleaned["month_label"], cleaned["month_key"],
                        cleaned["obs_year"], cleaned["foreman"], cleaned["field_status"], cleaned["clone"],
                        cleaned["observer"], cleaned["samples"], cleaned["hands"], cleaned["mb_total"],
                        cleaned["mb"], cleaned["rate"], cleaned["ews_status"], cleaned["rate_formula"],
                        cleaned["field_notes"], cleaned["anomaly_flag"], now, obs_id,
                    ),
                )
                db.commit()
                record_audit(
                    g.current_user["id"], g.current_user["username"], g.current_user["role"],
                    "RESUBMIT_OBSERVATION", f"obs:{obs_id}", f"Revisi dikirim ulang: {cleaned['pg']} {cleaned['block']}",
                )
                success = f"Revisi pengamatan #{obs_id} ({cleaned['block']}) berhasil dikirim ulang ke Supervisor."

    status_filter = request.args.get("status", "ALL")
    clauses = ["o.source_type = 'field_input'"]
    params = []
    if g.current_user["role"] == "pengamat":
        clauses.append("o.submitted_by = ?")
        params.append(g.current_user["id"])
    if status_filter in ("pending", "approved", "rejected"):
        clauses.append("o.approval_status = ?")
        params.append(status_filter)

    rows = db.execute(
        f"""
        SELECT o.*, u.full_name AS reviewer_name
        FROM observations o
        LEFT JOIN users u ON u.id = o.reviewed_by
        WHERE {' AND '.join(clauses)}
        ORDER BY o.updated_at DESC, o.id DESC
        LIMIT 120
        """,
        params,
    ).fetchall()

    return render_template(
        "pengamat/riwayat.html",
        rows=[dict(r) for r in rows],
        status_filter=status_filter,
        pg_regions=_load_pg_regions(),
        error=error,
        success=success,
    )
