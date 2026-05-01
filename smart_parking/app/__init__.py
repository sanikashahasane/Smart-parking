import os

from flask import Flask, redirect, url_for

from config import Config
from app.extensions import db, login_manager
from app.models import Slot
from app.routes.api import api_bp
from app.routes.admin import admin_bp
from app.routes.auth import auth_bp
from app.routes.booking import booking_bp
from app.routes.dashboard import dashboard_bp
from app.services.authz_service import is_admin_user
from app.utils.datetime_utils import format_ist


def create_app():
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)

    _ensure_sqlite_path(app)
    db.init_app(app)
    login_manager.init_app(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(booking_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(api_bp)

    @app.route("/home")
    def home_redirect():
        return redirect(url_for("dashboard.landing_page"))

    with app.app_context():
        db.create_all()
        seed_slots()

    @app.context_processor
    def inject_role_flags():
        return {"is_admin_user": is_admin_user}

    @app.template_filter("format_ist")
    def format_ist_filter(value):
        return format_ist(value)

    return app


def _ensure_sqlite_path(app):
    # Keep SQLite file under instance folder for Pi-friendly deployment.
    db_uri = app.config.get("SQLALCHEMY_DATABASE_URI", "")
    if db_uri.startswith("sqlite:///instance/"):
        os.makedirs(app.instance_path, exist_ok=True)


def seed_slots():
    if Slot.query.count() > 0:
        return

    slots = []
    slots.extend([Slot(slot_code=f"B{i}", slot_type="bike") for i in range(1, 6)])
    slots.extend([Slot(slot_code=f"C{i}", slot_type="car") for i in range(1, 6)])
    slots.extend([Slot(slot_code=f"S{i}", slot_type="suv") for i in range(1, 4)])
    db.session.add_all(slots)
    db.session.commit()

