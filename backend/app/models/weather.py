from app.utils.constants import FIELDS

schema = dict(
    city_id="int", timestamp="date", **dict.fromkeys(FIELDS, ["double", "int", "null"])
)
