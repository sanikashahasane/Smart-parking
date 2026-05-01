import csv
import io

from flask import Blueprint, Response, flash, redirect, render_template, request, session, url_for
from flask_login import current_user
from sqlalchemy import func

from app.extensions import db
from app.models import Booking, Slot, User
from app.services.authz_service import admin_required, is_admin_user
from app.services.sensor_service import SimulatedSensorService
from app.utils.datetime_utils import format_ist

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if email == "admin@gmail.com" and password == "87654321":
            session["is_admin_logged_in"] = True
            flash("Admin login successful.", "success")
            return redirect(url_for("admin.dashboard"))

        flash("Invalid admin credentials.", "error")

    return render_template("admin_login.html")


@admin_bp.route("/logout")
def admin_logout():
    session.pop("is_admin_logged_in", None)
    flash("Admin logged out.", "success")
    return redirect(url_for("dashboard.landing_page"))


@admin_bp.route("/dashboard")
@admin_required
def dashboard():
    total_slots = Slot.query.count()
    occupied_slots = Slot.query.filter_by(is_occupied=True).count()
    available_slots = total_slots - occupied_slots

    active_bookings = Booking.query.filter_by(status="active").count()
    completed_bookings = Booking.query.filter_by(status="completed").count()
    total_revenue = db_total_revenue()

    recent_bookings_desc = Booking.query.order_by(Booking.id.desc()).limit(10).all()
    recent_bookings = list(reversed(recent_bookings_desc))

    occupancy_percent = (occupied_slots / total_slots * 100) if total_slots else 0

    return render_template(
        "admin_dashboard.html",
        stats={
            "total_slots": total_slots,
            "occupied_slots": occupied_slots,
            "available_slots": available_slots,
            "occupancy_percent": round(occupancy_percent, 2),
            "active_bookings": active_bookings,
            "completed_bookings": completed_bookings,
            "total_revenue": float(total_revenue or 0),
        },
        recent_bookings=recent_bookings,
    )


@admin_bp.route("/manage")
@admin_required
def manage():
    users = User.query.order_by(User.created_at.desc()).all()
    slots = Slot.query.order_by(Slot.slot_code.asc()).all()
    return render_template("admin_manage.html", users=users, slots=slots)


@admin_bp.route("/sensor/update", methods=["POST"])
@admin_required
def sensor_update():
    slot_code = request.form.get("slot_code", "").strip().upper()
    occupancy_raw = request.form.get("is_occupied", "").strip().lower()
    is_occupied = occupancy_raw in ("1", "true", "yes", "occupied")

    sensor_service = SimulatedSensorService()
    slot = sensor_service.update_slot_from_sensor(slot_code, is_occupied)
    if not slot:
        flash("Sensor update failed: slot not found.", "error")
        return redirect(url_for("admin.manage"))

    db.session.commit()
    if is_occupied:
        flash(
            f"Sensor check-in captured for {slot.slot_code}.",
            "success",
        )
    else:
        flash(
            f"Sensor updated {slot.slot_code} to free. "
            "Use booking end for billing/checkout.",
            "success",
        )
    return redirect(url_for("admin.manage"))


@admin_bp.route("/slots/add", methods=["POST"])
@admin_required
def add_slot():
    slot_code = request.form.get("slot_code", "").strip().upper()
    slot_type = request.form.get("slot_type", "").strip().lower()
    sensor_pin_raw = request.form.get("sensor_pin", "").strip()

    if not slot_code or slot_type not in ("bike", "car", "suv"):
        flash("Provide valid slot code and slot type.", "error")
        return redirect(url_for("admin.manage"))

    if Slot.query.filter_by(slot_code=slot_code).first():
        flash("Slot code already exists.", "error")
        return redirect(url_for("admin.manage"))

    sensor_pin = int(sensor_pin_raw) if sensor_pin_raw.isdigit() else None
    db.session.add(Slot(slot_code=slot_code, slot_type=slot_type, sensor_pin=sensor_pin))
    db.session.commit()
    flash("Slot added successfully.", "success")
    return redirect(url_for("admin.manage"))


@admin_bp.route("/slots/<int:slot_id>/toggle", methods=["POST"])
@admin_required
def toggle_slot(slot_id):
    slot = Slot.query.get_or_404(slot_id)
    slot.is_occupied = not slot.is_occupied
    db.session.commit()
    flash(f"Slot {slot.slot_code} status updated.", "success")
    return redirect(url_for("admin.manage"))


@admin_bp.route("/export/bookings.csv")
@admin_required
def export_bookings_csv():
    rows = Booking.query.order_by(Booking.id.asc()).limit(5000).all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(
        [
            "booking_id",
            "user_email",
            "slot_code",
            "vehicle_type",
            "vehicle_number",
            "status",
            "checkin_time_ist",
            "checkout_time_ist",
            "hours_billed",
            "rate_per_hour",
            "total_cost",
        ]
    )

    for booking in rows:
        writer.writerow(
            [
                booking.id,
                booking.user.email,
                booking.slot.slot_code,
                booking.vehicle_type,
                booking.vehicle_number,
                booking.status,
                format_ist(booking.checkin_time),
                format_ist(booking.checkout.checkout_time) if booking.checkout else "-",
                booking.hours,
                booking.rate_per_hour,
                booking.total_cost,
            ]
        )

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=bookings_report.csv"},
    )


def db_total_revenue():
    return (
        Booking.query.filter_by(status="completed")
        .with_entities(func.sum(Booking.total_cost))
        .scalar()
    )

