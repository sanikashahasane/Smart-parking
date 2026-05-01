from app.models import Slot

COMPATIBILITY = {
    "bike": ["bike", "car", "suv"],
    "car": ["car", "suv"],
    "suv": ["suv"],
}


def find_best_slot(vehicle_type: str):
    allowed_slot_types = COMPATIBILITY.get(vehicle_type, [])
    if not allowed_slot_types:
        return None

    for slot_type in allowed_slot_types:
        slot = Slot.query.filter_by(slot_type=slot_type, is_occupied=False).first()
        if slot:
            return slot
    return None

