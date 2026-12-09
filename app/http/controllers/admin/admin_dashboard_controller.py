"""Admin Dashboard Controller."""
from flask import Blueprint, render_template
from app.database import get_db
from app.http.middleware.pastikan_role import pastikan_role
from app.models.security_event import security_summary

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/")
@pastikan_role("admin")
def index():
    db = get_db()
    stats = {
        "users_total": db.execute("SELECT COUNT(*) FROM users").fetchone()[0],
        "obs_total": db.execute("SELECT COUNT(*) FROM observations").fetchone()[0],
        "pending_total": db.execute("SELECT COUNT(*) FROM observations WHERE approval_status = 'pending'").fetchone()[0],
        "locations_total": db.execute("SELECT COUNT(*) FROM location_geo").fetchone()[0],
        "gps_verified": db.execute("SELECT COUNT(*) FROM location_geo WHERE coord_source LIKE 'GPS%'").fetchone()[0],
        "security": security_summary(),
    }
    return render_template("admin/index.html", stats=stats)
