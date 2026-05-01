import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-me")
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL", f"sqlite:///{os.path.join(BASE_DIR, 'instance', 'parking.db')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SENSOR_MODE = os.getenv("SENSOR_MODE", "simulated")
    FIREBASE_DB_URL = os.getenv("FIREBASE_DB_URL", "")
    FIREBASE_SLOT_PATH = os.getenv("FIREBASE_SLOT_PATH", "/slots/slot1.json")
    FIREBASE_AUTH = os.getenv("FIREBASE_AUTH", "")
    PI_API_KEY = os.getenv("PI_API_KEY", "smart-parking-pi-key")
    ADMIN_EMAILS = [
        email.strip().lower()
        for email in os.getenv("ADMIN_EMAILS", "admin@smartparking.local").split(",")
        if email.strip()
    ]

