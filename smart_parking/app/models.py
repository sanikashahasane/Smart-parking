from datetime import datetime

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from app.extensions import db, login_manager


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    bookings = db.relationship("Booking", backref="user", lazy=True)

    def set_password(self, raw_password):
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        return check_password_hash(self.password_hash, raw_password)


class Slot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    slot_code = db.Column(db.String(20), unique=True, nullable=False)
    slot_type = db.Column(db.String(10), nullable=False)  # bike/car/suv
    is_occupied = db.Column(db.Boolean, default=False, nullable=False)
    sensor_pin = db.Column(db.Integer, nullable=True)
    last_updated = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    bookings = db.relationship("Booking", backref="slot", lazy=True)


class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    slot_id = db.Column(db.Integer, db.ForeignKey("slot.id"), nullable=False)
    vehicle_type = db.Column(db.String(10), nullable=False)
    vehicle_number = db.Column(db.String(20), nullable=False)
    hours = db.Column(db.Integer, nullable=False)
    rate_per_hour = db.Column(db.Float, nullable=False)
    total_cost = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default="active", nullable=False)
    start_time = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    checkout = db.relationship(
        "Checkout", backref="booking", uselist=False, cascade="all, delete-orphan"
    )

    @property
    def checkin_time(self):
        # Keep a dedicated semantic accessor so sensor-based flow
        # can refer to check-in consistently.
        return self.start_time


class Checkout(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey("booking.id"), unique=True, nullable=False)
    checkout_time = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    actual_hours = db.Column(db.Integer, nullable=False)
    final_cost = db.Column(db.Float, nullable=False)


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

