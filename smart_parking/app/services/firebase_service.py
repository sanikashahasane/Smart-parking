import requests
from flask import current_app


def get_slot_live_data():
    base_url = current_app.config.get("FIREBASE_DB_URL", "").strip().rstrip("/")
    slot_path = current_app.config.get("FIREBASE_SLOT_PATH", "/slots/slot1.json").strip()
    auth = current_app.config.get("FIREBASE_AUTH", "").strip()

    if not base_url:
        return {
            "ok": False,
            "message": "Firebase DB URL is not configured.",
        }

    if not slot_path.startswith("/"):
        slot_path = f"/{slot_path}"
    if not slot_path.endswith(".json"):
        slot_path = f"{slot_path}.json"

    url = f"{base_url}{slot_path}"
    params = {"auth": auth} if auth else None

    response = requests.get(url, params=params, timeout=4)
    response.raise_for_status()
    data = response.json() or {}

    return {
        "ok": True,
        "source": "firebase",
        "slot": data,
    }
