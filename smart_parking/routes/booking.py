from flask import Blueprint, request, jsonify
from app.models import Slot, db

booking_bp = Blueprint('booking', __name__)

@booking_bp.route('/book-slot/<int:slot_id>', methods=['POST'])
def book_slot(slot_id):
    slot = Slot.query.get(slot_id)
    if slot:
        if not slot.is_occupied:
            slot.is_occupied = True
            db.session.commit()
            slots = Slot.query.all()
            return jsonify({
                'success': True,
                'slots': [{'id': s.id, 'label': s.label, 'is_occupied': s.is_occupied} for s in slots]
            })
        else:
            return jsonify({'success': False, 'message': 'Slot already occupied'})
    return jsonify({'success': False, 'message': 'Slot not found'})
