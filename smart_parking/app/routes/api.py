from flask import Blueprint, current_app, jsonify, request

from app.extensions import db
from app.services.sensor_service import SimulatedSensorService

api_bp = Blueprint("api", __name__, url_prefix="/api")


def _parse_bool(value):
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(value)
    if isinstance(value, str):
        normalized = value.strip().lower()
        if normalized in {"1", "true", "yes", "occupied", "on"}:
            return True
        if normalized in {"0", "false", "no", "free", "off"}:
            return False
    return None


@api_bp.route("/sensor/update", methods=["POST"])
def sensor_update():
    expected_api_key = current_app.config.get("PI_API_KEY", "").strip()
    provided_api_key = request.headers.get("X-API-KEY", "").strip()

    if expected_api_key and provided_api_key != expected_api_key:
        return jsonify({"ok": False, "message": "Unauthorized API key."}), 401

    payload = request.get_json(silent=True) or {}
    slot_code = str(payload.get("slot_code", "")).strip().upper()
    is_occupied = _parse_bool(payload.get("is_occupied"))

    if not slot_code:
        return jsonify({"ok": False, "message": "slot_code is required."}), 400
    if is_occupied is None:
        return jsonify({"ok": False, "message": "is_occupied must be boolean-like."}), 400

    sensor_service = SimulatedSensorService()
    slot = sensor_service.update_slot_from_sensor(slot_code, is_occupied)
    if not slot:
        return jsonify({"ok": False, "message": f"Slot '{slot_code}' not found."}), 404

    db.session.commit()
    return jsonify(
        {
            "ok": True,
            "message": "Slot updated successfully.",
            "slot": {
                "slot_code": slot.slot_code,
                "is_occupied": slot.is_occupied,
                "slot_type": slot.slot_type,
            },
        }
    )

