"""Supervisor Verification (ACC / Tolak) Controller."""
from flask import Blueprint, g, render_template, request
from app.database import get_db
from app.http.middleware.audit_trail import record_audit, utc_now_iso
from app.http.middleware.pastikan_role import pastikan_role
from app.http.requests.approval_request import validate_approval_payload

supervisor_bp = Blueprint("supervisor", __name__, url_prefix="/supervisor")


@supervisor_bp.route("/verifikasi", methods=["GET", "POST"])
@pastikan_role("supervisor", "admin")
def verifikasi():
    error = None
    success = None
    db = get_db()

    if request.method == "POST":
        obs_id = int(request.form.get("obs_id", 0) or 0)
        ok, payload, errors = validate_approval_payload(request.form)
        if not ok:
            error = " ".join(errors)
        else:
            row = db.execute("SELECT id, pg, block, rate, ews_status FROM observations WHERE id = ?", (obs_id,)).fetchone()
            if not row:
                error = "Data pengamatan tidak ditemukan."
            else:
                now = utc_now_iso()
                db.execute(
                    """
                    UPDATE observations
                    SET approval_status = ?, reviewed_by = ?, review_note = ?, reviewed_at = ?, updated_at = ?
                    WHERE id = ?
                    """,
                    (payload["decision"], g.current_user["id"], payload["review_note"], now, now, obs_id),
                )
                db.commit()
                label = "ACC / Disetujui" if payload["decision"] == "approved" else "Ditolak (Minta Revisi)"
                record_audit(
                    g.current_user["id"], g.current_user["username"], g.current_user["role"],
                    f"SUPERVISOR_{payload['decision'].upper()}", f"obs:{obs_id}",
                    f"{row['pg']} {row['block']} ({round(row['rate']*100,2)}%) -> {label}",
                )
                success = f"Pengamatan #{obs_id} ({row['pg']} · {row['block']}) ditandai: {label}."

    tab = request.args.get("tab", "pending")
    if tab == "all_field":
        where = "o.source_type = 'field_input'"
    elif tab == "anomaly":
        where = "o.anomaly_flag != ''"
    elif tab in ("approved", "rejected", "pending"):
        where = f"o.approval_status = '{tab}'" + (" AND o.source_type = 'field_input'" if tab == "approved" else "")
    else:
        where = "o.approval_status = 'pending'"

    rows = db.execute(
        f"""
        SELECT o.*, sub.full_name AS submitter_name, rev.full_name AS reviewer_name
        FROM observations o
        LEFT JOIN users sub ON sub.id = o.submitted_by
        LEFT JOIN users rev ON rev.id = o.reviewed_by
        WHERE {where}
        ORDER BY o.updated_at DESC, o.id DESC
        LIMIT 120
        """
    ).fetchall()

    counts = {
        "pending": db.execute("SELECT COUNT(*) FROM observations WHERE approval_status = 'pending'").fetchone()[0],
        "approved_field": db.execute("SELECT COUNT(*) FROM observations WHERE approval_status = 'approved' AND source_type = 'field_input'").fetchone()[0],
        "rejected": db.execute("SELECT COUNT(*) FROM observations WHERE approval_status = 'rejected'").fetchone()[0],
        "anomaly": db.execute("SELECT COUNT(*) FROM observations WHERE anomaly_flag != ''").fetchone()[0],
    }

    return render_template(
        "supervisor/verifikasi.html",
        rows=[dict(r) for r in rows],
        tab=tab,
        counts=counts,
        error=error,
        success=success,
    )
