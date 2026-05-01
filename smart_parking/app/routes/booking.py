from datetime import datetime
from math import ceil

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app.extensions import db
from app.models import Booking, Checkout, Slot
from app.services.authz_service import is_admin_user
from app.services.allocation_service import find_best_slot
from app.services.pricing_service import calculate_total, get_rate
from app.utils.datetime_utils import format_ist

booking_bp = Blueprint("booking", __name__)


@booking_bp.route("/book", methods=["GET", "POST"])
@login_required
def book_slot():
    selected_slot_code = request.values.get("slot_code", "").strip().upper()

    if request.method == "POST":
        vehicle_type = request.form.get("vehicle_type", "").lower().strip()
        vehicle_number = request.form.get("vehicle_number", "").strip().upper()
        hours_raw = request.form.get("hours", "0").strip()

        try:
            hours = int(hours_raw)
        except ValueError:
            flash("Hours must be a number.", "error")
            return render_template("booking_form.html")

        if vehicle_type not in ("bike", "car", "suv") or not vehicle_number or hours < 1:
            flash("Please enter valid booking details.", "error")
            return render_template("booking_form.html", selected_slot_code=selected_slot_code)

        slot = _resolve_slot(vehicle_type, selected_slot_code)
        if not slot:
            flash("Selected slot is not available/compatible right now.", "error")
            return render_template("booking_form.html", selected_slot_code=selected_slot_code)

        rate = get_rate(vehicle_type)
        total_cost = calculate_total(vehicle_type, hours)

        booking = Booking(
            user_id=current_user.id,
            slot_id=slot.id,
            vehicle_type=vehicle_type,
            vehicle_number=vehicle_number,
            hours=hours,
            rate_per_hour=rate,
            total_cost=total_cost,
        )
        slot.is_occupied = True

        db.session.add(booking)
        db.session.commit()

        flash("Slot booked successfully.", "success")
        return redirect(url_for("booking.booking_success", booking_id=booking.id))

    return render_template("booking_form.html", selected_slot_code=selected_slot_code)


def _resolve_slot(vehicle_type, selected_slot_code):
    if not selected_slot_code:
        return find_best_slot(vehicle_type)

    slot = Slot.query.filter_by(slot_code=selected_slot_code, is_occupied=False).first()
    if not slot:
        return None

    allowed_slot_types = {
        "bike": {"bike", "car", "suv"},
        "car": {"car", "suv"},
        "suv": {"suv"},
    }
    if slot.slot_type not in allowed_slot_types.get(vehicle_type, set()):
        return None
    return slot


@booking_bp.route("/booking/<int:booking_id>/success")
@login_required
def booking_success(booking_id):
    booking = Booking.query.filter_by(id=booking_id, user_id=current_user.id).first_or_404()
    return render_template("booking_success.html", booking=booking)


@booking_bp.route("/bookings")
@login_required
def booking_history():
    bookings = (
        Booking.query.filter_by(user_id=current_user.id)
        .order_by(Booking.start_time.desc())
        .all()
    )
    return render_template("booking_history.html", bookings=bookings)


@booking_bp.route("/booking/<int:booking_id>/end", methods=["POST"])
@login_required
def end_booking(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    can_manage_booking = booking.user_id == current_user.id or is_admin_user(current_user)

    if not can_manage_booking:
        flash("You are not allowed to end this booking.", "error")
        return redirect(url_for("booking.booking_history"))

    if booking.status != "active":
        flash("This booking is already completed.", "error")
        return redirect(url_for("booking.booking_history"))

    elapsed_seconds = (datetime.utcnow() - booking.start_time).total_seconds()
    actual_hours = max(1, ceil(elapsed_seconds / 3600))
    final_cost = booking.rate_per_hour * actual_hours

    booking.status = "completed"
    booking.hours = actual_hours
    booking.total_cost = final_cost
    booking.slot.is_occupied = False
    checkout = booking.checkout
    if checkout is None:
        checkout = Checkout(
            booking_id=booking.id,
            actual_hours=actual_hours,
            final_cost=final_cost,
        )
        db.session.add(checkout)
    else:
        checkout.actual_hours = actual_hours
        checkout.final_cost = final_cost
        checkout.checkout_time = datetime.utcnow()
    db.session.commit()

    flash(
        f"Booking ended at {format_ist(checkout.checkout_time)} "
        f"(Actual: {actual_hours} hour(s), Final: Rs. {final_cost}).",
        "success",
    )
    if is_admin_user(current_user):
        return redirect(url_for("admin.dashboard"))
    return redirect(url_for("booking.booking_history"))

