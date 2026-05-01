from collections import defaultdict

from flask import Blueprint, jsonify, render_template
from flask_login import login_required

from app.models import Booking, Slot
from app.services.pricing_service import get_pricing_chart
from app.services.wrong_parking_service import detector
from app.utils.datetime_utils import to_ist

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
def landing_page():
    all_slots = Slot.query.all()
    stats = _build_slot_stats(all_slots)
    busy_by_day = _build_busy_by_day()
    pricing_chart = get_pricing_chart()
    return render_template(
        "home.html",
        stats=stats,
        busy_by_day=busy_by_day,
        pricing_chart=pricing_chart,
    )


@dashboard_bp.route("/dashboard")
@login_required
def home():
    all_slots = Slot.query.all()
    stats = _build_slot_stats(all_slots)
    return render_template("dashboard.html", stats=stats, slots=all_slots)


@dashboard_bp.route("/api/wrong-parking-status")
@login_required
def wrong_parking_status():
    try:
        return jsonify(detector.check())
    except Exception as exc:  # pragma: no cover - runtime device errors
        return (
            jsonify(
                {
                    "wrong_parking": False,
                    "overlap_ratio": 0.0,
                    "camera_available": False,
                    "message": f"Camera service unavailable: {exc}",
                }
            ),
            503,
        )


@dashboard_bp.route("/api/pi-status")
@login_required
def pi_status():
    try:
        all_slots = Slot.query.all()
        available_slots = len([slot for slot in all_slots if not slot.is_occupied])
        wrong_parking = detector.check()

        return jsonify(
            {
                "ok": True,
                "source": "flask",
                "slot": {
                    "status": "online",
                    "occupied": available_slots == 0,
                    "assist_mode": wrong_parking.get("camera_available", False),
                    "available_count": available_slots,
                    "total_count": len(all_slots),
                    "wrong_parking": wrong_parking.get("wrong_parking", False),
                    "message": wrong_parking.get("message", ""),
                },
            }
        )
    except Exception as exc:
        return (
            jsonify(
                {
                    "ok": False,
                    "source": "flask",
                    "message": f"Flask status read failed: {exc}",
                }
            ),
            503,
        )


def _build_slot_stats(all_slots):
    return {
        "total": len(all_slots),
        "available": len([s for s in all_slots if not s.is_occupied]),
        "bike_available": len(
            [s for s in all_slots if s.slot_type == "bike" and not s.is_occupied]
        ),
        "car_available": len(
            [s for s in all_slots if s.slot_type == "car" and not s.is_occupied]
        ),
        "suv_available": len(
            [s for s in all_slots if s.slot_type == "suv" and not s.is_occupied]
        ),
    }


def _build_busy_by_day():
    weekday_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    day_hour_counts = defaultdict(lambda: defaultdict(int))

    bookings = Booking.query.all()
    for booking in bookings:
        local_checkin = to_ist(booking.checkin_time)
        day_idx = local_checkin.weekday()
        day_hour_counts[day_idx][local_checkin.hour] += 1

    busy_rows = []
    for day_idx, day_name in enumerate(weekday_names):
        hour_map = day_hour_counts.get(day_idx, {})
        if not hour_map:
            busy_rows.append({"day": day_name, "peak_time": "-", "bookings": 0})
            continue

        peak_hour = max(hour_map, key=hour_map.get)
        peak_count = hour_map[peak_hour]
        peak_label = f"{peak_hour:02d}:00-{(peak_hour + 1) % 24:02d}:00"
        busy_rows.append({"day": day_name, "peak_time": peak_label, "bookings": peak_count})

    return busy_rows

