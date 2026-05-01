RATES = {
    "bike": 20,
    "car": 40,
    "suv": 60,
}

DAY_MULTIPLIER = 1.0
NIGHT_MULTIPLIER = 1.25


def get_rate(vehicle_type: str) -> int:
    return RATES.get(vehicle_type, 0)


def calculate_total(vehicle_type: str, hours: int) -> float:
    return get_rate(vehicle_type) * hours


def get_pricing_chart():
    chart = []
    for vehicle_type, base_rate in RATES.items():
        chart.append(
            {
                "vehicle_type": vehicle_type.upper(),
                "day_rate": round(base_rate * DAY_MULTIPLIER, 2),
                "night_rate": round(base_rate * NIGHT_MULTIPLIER, 2),
            }
        )
    return chart

