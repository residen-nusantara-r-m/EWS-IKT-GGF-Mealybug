"""Flask Application Factory for EWS MealyBug IKT."""
from datetime import timedelta
from flask import Flask, g, jsonify
from dotenv import load_dotenv
from app.config import Config
from app.database import close_db, init_db
from app.http.middleware.pastikan_role import load_authenticated_user
from app.http.middleware.security_shield import ensure_csrf_token, init_security_shield
from app.services.seed_service import seed_if_empty
from app.services.supabase_service import supabase_health


def create_app() -> Flask:
    load_dotenv()
    app = Flask(
        __name__,
        template_folder="../resources/views",
        static_folder="../public",
        static_url_path="/public",
    )
    app.config.from_object(Config)
    app.permanent_session_lifetime = timedelta(hours=12)

    app.teardown_appcontext(close_db)

    with app.app_context():
        init_db()
        seed_if_empty()

    init_security_shield(app)

    @app.before_request
    def _bind_user():
        load_authenticated_user()

    @app.context_processor
    def _inject_globals():
        return {
            "current_user": g.get("current_user"),
            "csrf_token": ensure_csrf_token(),
        }

    # Import and register blueprints (including sub-module route decorators)
    from app.http.controllers.auth_controller import auth_bp
    from app.http.controllers.dashboard_controller import dashboard_bp
    from app.http.controllers.sap_mitigasi_controller import sap_bp
    from app.http.controllers.temuan_ph_controller import temuan_bp
    from app.http.controllers.admin import (  # noqa: F401
        admin_dashboard_controller,
        lokasi_controller,
        security_log_controller,
        user_controller,
    )
    from app.http.controllers.pengamat import (  # noqa: F401
        input_data_controller,
        riwayat_controller,
    )
    from app.http.controllers.supervisor import (  # noqa: F401
        trace_audit_controller,
        verifikasi_controller,
    )

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(sap_bp)
    app.register_blueprint(temuan_bp)
    app.register_blueprint(admin_dashboard_controller.admin_bp)
    app.register_blueprint(input_data_controller.pengamat_bp)
    app.register_blueprint(verifikasi_controller.supervisor_bp)

    @app.route("/healthz")
    def healthz():
        supabase_status = supabase_health(app.config)
        overall_status = "ok" if supabase_status["configured"] else "ok"
        return jsonify(
            {
                "status": overall_status,
                "service": "ews-mealybug-ikt",
                "supabase": supabase_status,
            }
        )

    return app
