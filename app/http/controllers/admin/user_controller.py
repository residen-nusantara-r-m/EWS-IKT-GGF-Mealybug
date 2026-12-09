"""Admin User Management Controller."""
from flask import flash, g, redirect, render_template, request, url_for
from app.database import get_db
from app.http.controllers.admin.admin_dashboard_controller import admin_bp
from app.http.middleware.audit_trail import record_audit
from app.http.middleware.pastikan_role import pastikan_role
from app.http.requests.auth_request import validate_create_user
from app.models.user import create_user, find_by_identifier, hash_password, list_all_users


@admin_bp.route("/users", methods=["GET", "POST"])
@pastikan_role("admin")
def users():
    error = None
    success = None

    if request.method == "POST":
        action = request.form.get("action", "create")
        db = get_db()

        if action == "create":
            ok, payload, errors = validate_create_user(request.form)
            if not ok:
                error = " ".join(errors)
            elif find_by_identifier(payload["username"]) or find_by_identifier(payload["email"]):
                error = "Username atau email sudah terdaftar."
            else:
                new_id = create_user(**payload)
                record_audit(
                    g.current_user["id"], g.current_user["username"], g.current_user["role"],
                    "CREATE_USER", f"user:{new_id}", f"Membuat akun {payload['username']} ({payload['role']})",
                )
                success = f"Akun '{payload['username']}' ({payload['role']}) berhasil ditambahkan."

        elif action == "toggle_active":
            target_id = int(request.form.get("user_id", 0) or 0)
            if target_id == g.current_user["id"]:
                error = "Admin tidak dapat menonaktifkan akunnya sendiri."
            else:
                row = db.execute("SELECT username, is_active FROM users WHERE id = ?", (target_id,)).fetchone()
                if row:
                    new_state = 0 if row["is_active"] else 1
                    db.execute("UPDATE users SET is_active = ? WHERE id = ?", (new_state, target_id))
                    if new_state == 0:
                        db.execute("UPDATE user_sessions SET revoked = 1 WHERE user_id = ?", (target_id,))
                    db.commit()
                    record_audit(
                        g.current_user["id"], g.current_user["username"], g.current_user["role"],
                        "TOGGLE_USER", f"user:{target_id}", f"{row['username']} -> active={new_state}",
                    )
                    success = f"Status akun '{row['username']}' diperbarui."

        elif action == "unlock":
            target_id = int(request.form.get("user_id", 0) or 0)
            db.execute("UPDATE users SET failed_attempts = 0, locked_until = NULL WHERE id = ?", (target_id,))
            db.commit()
            record_audit(g.current_user["id"], g.current_user["username"], g.current_user["role"], "UNLOCK_USER", f"user:{target_id}", "Reset lockout akun")
            success = "Kunci akun berhasil dibuka."

        elif action == "reset_password":
            target_id = int(request.form.get("user_id", 0) or 0)
            new_pw = str(request.form.get("new_password", "") or "")
            if len(new_pw) < 8:
                error = "Password baru minimal 8 karakter."
            else:
                db.execute("UPDATE users SET password_hash = ?, failed_attempts = 0, locked_until = NULL WHERE id = ?", (hash_password(new_pw), target_id))
                db.execute("UPDATE user_sessions SET revoked = 1 WHERE user_id = ?", (target_id,))
                db.commit()
                record_audit(g.current_user["id"], g.current_user["username"], g.current_user["role"], "RESET_PASSWORD", f"user:{target_id}", "Reset password & revoke sessions")
                success = "Password diperbarui dan sesi lama dicabut."

    return render_template("admin/users.html", users=list_all_users(), error=error, success=success)
