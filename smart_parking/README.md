# Smart Parking Starter (Flask + SQLite)

Beginner-friendly starter project for:
- User authentication
- Dashboard with parking availability
- Slot booking with dynamic pricing
- SQLite persistence
- Modular simulation layer ready for GPIO upgrade

## 1) Setup

```powershell
cd C:\Users\hp\smart_parking
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## 2) Run

```powershell
python app.py
```

Open: http://127.0.0.1:5000

## 3) Default Slot Seed

- Bike slots: B1-B5
- Car slots: C1-C5
- SUV slots: S1-S3

## 4) GPIO Upgrade Path

1. Add `GPIOSensorService` in `app/services/sensor_service.py` or `app/hardware/`.
2. Read pin values and update `Slot.is_occupied`.
3. Switch via env variable:
   - `SENSOR_MODE=simulated` (current)
   - `SENSOR_MODE=gpio` (future)

## 5) Notes for Demo

- Keep this as simulation mode if hardware is not connected.
- Show architecture and explain where GPIO service plugs in.

## 6) Admin Panel + End Booking

- Admin route: `/admin/dashboard`
- Admin access is email-based via env var `ADMIN_EMAILS`

Example:

```powershell
$env:ADMIN_EMAILS="your-email@example.com"
python app.py
```

From booking history or admin panel, click **End** on active bookings to:
- mark booking as `completed`
- free the linked slot (`is_occupied=False`)

Checkout now stores:
- checkout timestamp
- actual billed hours (rounded up)
- final cost based on actual parked time

## 7) Admin Management + CSV Export

- Manage page: `/admin/manage`
  - View users
  - Add slots
  - Toggle slot occupied/free state
- Export report: `/admin/export/bookings.csv`
  - Includes booking status, checkout timestamp, billed hours, and cost

## 8) Wrong Parking Detection Mode

- Dashboard polls `/api/wrong-parking-status`
- Camera mode can be controlled with `PYCAM_MODE`:
  - `PYCAM_MODE=simulated` (default): always use simulation (best for demos)
  - `PYCAM_MODE=auto`: explicitly enable camera mode (falls back to simulation if unavailable)

## 9) Raspberry Pi Sensor API

- Endpoint: `POST /api/sensor/update`
- Auth header: `X-API-KEY` (default key from config: `smart-parking-pi-key`)
- Body JSON:
  - `slot_code` (example: `B1`)
  - `is_occupied` (`true`/`false`)

Example request:

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:5000/api/sensor/update" `
  -Method Post `
  -Headers @{ "X-API-KEY" = "smart-parking-pi-key" } `
  -ContentType "application/json" `
  -Body '{"slot_code":"B1","is_occupied":true}'
```

