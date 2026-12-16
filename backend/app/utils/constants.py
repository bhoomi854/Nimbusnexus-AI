from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")
FIELDS = ["temperature", "humidity", "precipitation", "wind_speed", "surface_pressure"]
SOURCE = [
    "temperature_2m",
    "relative_humidity_2m",
    "precipitation",
    "wind_speed_10m",
    "surface_pressure",
]
UNITS = ["°C", "%", "mm", "km/h", "hPa"]
SEASONS = ["Winter", "Pre-monsoon", "Southwest monsoon", "Post-monsoon"]
CITIES = [
    dict(city_id=i, name=n, state=s, latitude=a, longitude=b)
    for i, n, s, a, b in [
        (1, "Bengaluru", "Karnataka", 12.9716, 77.5946),
        (2, "Chennai", "Tamil Nadu", 13.0827, 80.2707),
        (3, "Hyderabad", "Telangana", 17.385, 78.4867),
    ]
]
