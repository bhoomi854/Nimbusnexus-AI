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
        (4, "Mysuru", "Karnataka", 12.29791, 76.63925),
        (5, "Mangaluru", "Karnataka", 12.91723, 74.85603),
        (6, "Kochi", "Kerala", 9.93988, 76.26022),
        (7, "Thiruvananthapuram", "Kerala", 8.4855, 76.94924),
        (8, "Coimbatore", "Tamil Nadu", 11.00555, 76.96612),
        (9, "Madurai", "Tamil Nadu", 9.919, 78.11953),
        (10, "Visakhapatnam", "Andhra Pradesh", 17.68009, 83.20161),
    ]
]
