"""Temuan Masalah PH & Berita Lapangan Controller (Real-time Admin Input & Public Feed)."""
import secrets
from pathlib import Path
from flask import Blueprint, g, redirect, render_template, request, url_for
from app.config import BASE_DIR
from app.database import get_db
from app.http.middleware.audit_trail import record_audit, utc_now_iso
from app.http.middleware.pastikan_role import login_required, pastikan_role
from app.http.middleware.security_shield import sanitize_text, scan_uploaded_image

temuan_bp = Blueprint("temuan", __name__, url_prefix="/temuan-ph")


@temuan_bp.route("/")
@login_required
def index():
    pg = request.args.get("pg", "ALL")
    severity = request.args.get("severity", "ALL")
    clauses = []
    params = []
    if pg and pg != "ALL":
        clauses.append("pg = ?")
        params.append(pg)
    if severity and severity != "ALL":
        clauses.append("severity = ?")
        params.append(severity)
    where_sql = ("WHERE " + " AND ".join(clauses)) if clauses else ""
    db = get_db()
    items = [dict(r) for r in db.execute(f"SELECT * FROM field_news {where_sql} ORDER BY id DESC LIMIT 60", params).fetchall()]
    return render_template("temuan/index.html", items=items, pg_filter=pg, severity_filter=severity)


@temuan_bp.route("/create", methods=["POST"])
@pastikan_role("admin")
def create():
    title = sanitize_text(request.form.get("title", ""), 160)
    category = sanitize_text(request.form.get("category", "Temuan PH"), 40)
    pg = sanitize_text(request.form.get("pg", "ALL"), 16)
    location_code = sanitize_text(request.form.get("location_code", ""), 40).upper()
    severity = sanitize_text(request.form.get("severity", "Info"), 20)
    summary = sanitize_text(request.form.get("summary", ""), 300)
    content = sanitize_text(request.form.get("content", ""), 2000)

    if len(title) < 4 or len(summary) < 5:
        return redirect(url_for("temuan.index"))

    if severity not in ("Info", "Perhatian", "Kritis"):
        severity = "Info"

    image_path = "/public/img/plantation-1.jpg"
    if "image_file" in request.files and request.files["image_file"].filename:
        f = request.files["image_file"]
        raw = f.read()
        ok, ext_or_err = scan_uploaded_image(f.filename, raw)
        if ok:
            fname = f"ph_{secrets.token_hex(8)}.{ext_or_err}"
            save_dir = BASE_DIR / "public" / "uploads" / "news"
            save_dir.mkdir(parents=True, exist_ok=True)
            (save_dir / fname).write_bytes(raw)
            image_path = f"/public/uploads/news/{fname}"

    now = utc_now_iso()
    db = get_db()
    cur = db.execute(
        """
        INSERT INTO field_news
        (title, category, pg, location_code, severity, summary, content, image_path, author_id, author_name, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (title, category, pg, location_code, severity, summary, content or summary, image_path, g.current_user["id"], g.current_user["full_name"], now, now),
    )
    db.commit()
    record_audit(g.current_user["id"], g.current_user["username"], g.current_user["role"], "CREATE_NEWS", f"news:{cur.lastrowid}", title)
    return redirect(url_for("temuan.index"))


@temuan_bp.route("/delete/<int:news_id>", methods=["POST"])
@pastikan_role("admin")
def delete(news_id: int):
    db = get_db()
    db.execute("DELETE FROM field_news WHERE id = ?", (news_id,))
    db.commit()
    record_audit(g.current_user["id"], g.current_user["username"], g.current_user["role"], "DELETE_NEWS", f"news:{news_id}", "Hapus berita temuan PH")
    return redirect(url_for("temuan.index"))
