"""Admin Security Shield, Anti-Malware Scanner, Audit Logs, and Safe CSV Import Controller."""
import csv
import io
from flask import g, render_template, request
from app.http.controllers.admin.admin_dashboard_controller import admin_bp
from app.http.middleware.audit_trail import record_audit, record_security_event
from app.http.middleware.pastikan_role import pastikan_role
from app.http.middleware.security_shield import scan_uploaded_csv
from app.http.requests.observation_request import validate_observation_input
from app.models.observation import create_field_observation
from app.models.security_event import list_audit_logs, list_security_events, security_summary


@admin_bp.route("/security", methods=["GET", "POST"])
@pastikan_role("admin")
def security():
    error = None
    success = None

    if request.method == "POST" and "csv_file" in request.files:
        uploaded = request.files["csv_file"]
        raw_bytes = uploaded.read()
        ok, msg = scan_uploaded_csv(uploaded.filename or "", raw_bytes)
        if not ok:
            record_security_event("CRITICAL", "MALWARE_UPLOAD_BLOCKED", f"File '{uploaded.filename}': {msg}", username=g.current_user["username"], blocked=True)
            error = msg
        else:
            text_stream = io.StringIO(raw_bytes.decode("utf-8-sig"))
            reader = csv.DictReader(text_stream)
            imported = 0
            rejected_rows = 0
            for idx, row in enumerate(reader):
                if idx >= 500:
                    break
                valid, cleaned, _ = validate_observation_input(row, observer_default=g.current_user["full_name"])
                if valid:
                    create_field_observation(cleaned, g.current_user["id"], source_type="csv_import", approval_status="approved")
                    imported += 1
                else:
                    rejected_rows += 1
            record_audit(g.current_user["id"], g.current_user["username"], g.current_user["role"], "CSV_IMPORT", "observations", f"Imported={imported}, skipped={rejected_rows}")
            success = f"Scan Anti-Malware LULUS. {imported} baris diimpor (dilewati: {rejected_rows})."

    return render_template(
        "admin/security.html",
        summary=security_summary(),
        events=list_security_events(100),
        audits=list_audit_logs(100),
        error=error,
        success=success,
    )
