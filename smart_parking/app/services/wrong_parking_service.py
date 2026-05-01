import os
import time

import numpy as np

try:
    import cv2
except ImportError:  # pragma: no cover - optional dependency at runtime
    cv2 = None


# Demo lane region used for pixel-overlap detection.
# You can tune these points based on your actual camera angle.
PARKING_LINE_POLYGON = np.array(
    [
        [180, 180],
        [460, 180],
        [460, 280],
        [180, 280],
    ],
    dtype=np.int32,
)
MIN_OVERLAP_RATIO = 0.2


class WrongParkingDetector:
    def __init__(self):
        self._cap = None
        self._last_read = 0.0
        self._cache_seconds = 2.0
        # Keep simulation as the safe default so laptop webcam is never opened
        # unless explicitly enabled with PYCAM_MODE=auto.
        self._mode = os.getenv("PYCAM_MODE", "simulated").strip().lower()
        self._last_result = {
            "wrong_parking": False,
            "overlap_ratio": 0.0,
            "camera_available": False,
            "message": "Camera not initialized.",
        }

    def _ensure_camera(self):
        if cv2 is None:
            return False
        if self._cap is None:
            self._cap = cv2.VideoCapture(0)
        return bool(self._cap and self._cap.isOpened())

    def check(self):
        now = time.time()
        if now - self._last_read < self._cache_seconds:
            return self._last_result

        if self._mode == "simulated":
            return self._simulated_result(now)

        if not self._ensure_camera():
            # Auto-fallback keeps dashboard demos running even without hardware.
            return self._simulated_result(now, "Camera unavailable. Using simulation mode.")

        success, frame = self._cap.read()
        if not success or frame is None:
            self._last_result = {
                "wrong_parking": False,
                "overlap_ratio": 0.0,
                "camera_available": False,
                "message": "Unable to read frame from camera.",
            }
            self._last_read = now
            return self._last_result

        h, w = frame.shape[:2]
        lane_mask = np.zeros((h, w), dtype=np.uint8)
        cv2.fillPoly(lane_mask, [PARKING_LINE_POLYGON], 255)

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        blur = cv2.GaussianBlur(gray, (5, 5), 0)
        _, car_mask = cv2.threshold(blur, 90, 255, cv2.THRESH_BINARY_INV)

        overlap = cv2.bitwise_and(lane_mask, car_mask)
        lane_pixels = float(np.count_nonzero(lane_mask))
        overlap_pixels = float(np.count_nonzero(overlap))
        overlap_ratio = overlap_pixels / lane_pixels if lane_pixels else 0.0
        is_wrong = overlap_ratio >= MIN_OVERLAP_RATIO

        self._last_result = {
            "wrong_parking": is_wrong,
            "overlap_ratio": round(overlap_ratio, 4),
            "camera_available": True,
            "message": "Wrong parking detected." if is_wrong else "Parking alignment is okay.",
        }
        self._last_read = now
        return self._last_result

    def _simulated_result(self, now, prefix="Simulation mode active."):
        phase = int(now / 5) % 6
        overlap_ratio = 0.32 if phase in (1, 4) else 0.08
        is_wrong = overlap_ratio >= MIN_OVERLAP_RATIO
        self._last_result = {
            "wrong_parking": is_wrong,
            "overlap_ratio": overlap_ratio,
            "camera_available": False,
            "message": (
                f"{prefix} Wrong parking detected (simulated)."
                if is_wrong
                else f"{prefix} Parking alignment is okay (simulated)."
            ),
        }
        self._last_read = now
        return self._last_result


detector = WrongParkingDetector()
