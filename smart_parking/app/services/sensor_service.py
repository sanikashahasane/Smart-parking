from app.models import Slot


class BaseSensorService:
    def sync_slot_states(self):
        raise NotImplementedError

    def update_slot_from_sensor(self, slot_code: str, is_occupied: bool):
        raise NotImplementedError


class SimulatedSensorService(BaseSensorService):
    """
    In simulation mode, we keep DB as source of truth.
    This method is still present so interface remains same
    when switching to GPIO-based service later.
    """

    def sync_slot_states(self):
        return Slot.query.all()

    def update_slot_from_sensor(self, slot_code: str, is_occupied: bool):
        slot = Slot.query.filter_by(slot_code=slot_code).first()
        if not slot:
            return None
        slot.is_occupied = is_occupied
        return slot

