const rates = {
  bike: 20,
  car: 40,
  suv: 60
};

const typeInput = document.getElementById("vehicle_type");
const hoursInput = document.getElementById("hours");
const totalElement = document.getElementById("total_cost");

function updateTotal() {
  if (!typeInput || !hoursInput || !totalElement) return;
  const vehicleType = typeInput.value;
  const hours = Number(hoursInput.value || 0);
  const total = (rates[vehicleType] || 0) * hours;
  totalElement.textContent = String(total);
}

if (typeInput && hoursInput) {
  typeInput.addEventListener("change", updateTotal);
  hoursInput.addEventListener("input", updateTotal);
}

const wrongParkingPopup = document.getElementById("wrong-parking-popup");
const parkingStatusText = document.getElementById("parking-status-text");

let popupTimeoutId = null;

function showWrongParkingPopup() {
  if (!wrongParkingPopup) return;
  wrongParkingPopup.classList.remove("hidden");
  if (popupTimeoutId) {
    clearTimeout(popupTimeoutId);
  }
  popupTimeoutId = setTimeout(() => {
    wrongParkingPopup.classList.add("hidden");
  }, 4500);
}

async function pollWrongParkingStatus() {
  if (!parkingStatusText) return;

  try {
    const response = await fetch(`${window.location.origin}/api/pi-status`, {
      headers: { "X-Requested-With": "XMLHttpRequest" }
    });
    if (!response.ok) {
      parkingStatusText.textContent = `Pi status unavailable (HTTP ${response.status}).`;
      return;
    }

    const contentType = response.headers.get("content-type") || "";
    if (!contentType.includes("application/json")) {
      parkingStatusText.textContent = "Unexpected server response. Please login again.";
      return;
    }

    const data = await response.json();
    if (!data.ok) {
      parkingStatusText.textContent = data.message || "Server connection failed.";
      return;
    }

    const slot = data.slot || {};
    const status = slot.status || "unknown";
    const occupiedText = slot.occupied ? "Full" : "Slots Available";
    const assistMode = slot.assist_mode ? "ON" : "OFF";
    const countsText = `${slot.available_count ?? 0}/${slot.total_count ?? 0} available`;
    parkingStatusText.textContent = `Status: ${status} | Parking: ${occupiedText} | Count: ${countsText} | Camera: ${assistMode}`;

    if (slot.wrong_parking) {
      showWrongParkingPopup();
    }
  } catch (error) {
    parkingStatusText.textContent = "Connection failed. Please check Flask server.";
  }
}

if (parkingStatusText) {
  pollWrongParkingStatus();
  setInterval(pollWrongParkingStatus, 5000);
}

