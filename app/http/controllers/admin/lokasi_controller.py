"""Admin Location & GPS Coordinate Management Controller."""
from flask import g, render_template, request
from app.http.controllers.admin.admin_dashboard_controller import admin_bp
from app.http.middleware.audit_trail import record_audit
from app.http.middleware.pastikan_role import pastikan_role
from app.models.location_geo import list_locations, update_location_coords


@admin_bp.route("/lokasi", methods=["GET", "POST"])
@pastikan_role("admin")
def lokasi():
    error = None
    success = None

    if request.method == "POST":
        try:
            loc_id = int(request.form.get("loc_id", 0))
            lat = round(float(request.form.get("lat", 0)), 6)
            lng = round(float(request.form.get("lng", 0)), 6)
            if not (-6.2 <= lat <= -3.5 and 103.5 <= lng <= 106.5):
                error = "Koordinat harus berada di rentang wilayah Lampung (-6.2..-3.5, 103.5..106.5)."
            else:
                if update_location_coords(loc_id, lat, lng, "GPS Resmi Admin", g.current_user["username"]):
                    record_audit(g.current_user["id"], g.current_user["username"], g.current_user["role"], "UPDATE_GEO", f"location_geo:{loc_id}", f"Update GPS ({lat}, {lng})")
                    success = "Koordinat GPS blok berhasil diperbarui dan langsung tersinkron ke Live Map."
                else:
                    error = "Lokasi tidak ditemukan."
        except ValueError:
            error = "Format koordinat tidak valid."

    pg = request.args.get("pg", "ALL")
    search = request.args.get("q", "").strip()
    items = list_locations(pg=pg, search=search, limit=250)
    return render_template("admin/lokasi.html", locations=items, pg_filter=pg, search=search, error=error, success=success)
