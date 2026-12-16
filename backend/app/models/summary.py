base = dict(
    city_id="int",
    valid_record_count="int",
    expected_record_count="int",
    completeness_percentage="double",
    **dict.fromkeys(
        "min_temperature max_temperature avg_temperature total_rainfall avg_humidity avg_wind_speed avg_pressure".split(),
        ["double", "int", "null"],
    ),
)
daily = dict(base, date="string")
monthly = dict(base, year="int", month="int", rainy_days="int")
