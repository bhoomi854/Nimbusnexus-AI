# MongoDB Atlas

Create an Atlas project and cluster. Follow the [database user guide](https://www.mongodb.com/docs/atlas/security-add-mongodb-users/) to create a dedicated user restricted to nimbusnexus_db. The provisioning account needs readWrite and dbAdmin on this database for collection validators, collMod, indexes and seeding. The API needs read access to weather collections and read/write access to users. See [account storage](authentication.md). Keep import credentials off public servers.

In [Network Access](https://www.mongodb.com/docs/atlas/security/ip-access-list/) add the development machine's current public IP only. Update the entry if the address changes. Never open access to all addresses. In [Connect](https://www.mongodb.com/docs/atlas/connect-to-database-deployment/) choose Drivers and Python. Place the resulting SRV connection string only in MONGODB_URI in backend/.env. Percent-encode username and password components separately. Keep TLS enabled. Restart FastAPI after configuration changes. A 503 from /health/db means the actual ping was unsuccessful or configuration is missing.

## Collection references

```mermaid
flowchart LR
 cities -->|city_id| weather_records
 cities -->|city_id| daily_summary
 cities -->|city_id| monthly_summary
 cities -->|city_id| unusual_weather
 weather_records -.-> daily_summary
 weather_records -.-> monthly_summary
 daily_summary -.-> unusual_weather
```

Weather documents have MongoDB _id and integer city_id. Application checks require a seeded city. Collection validators restrict IDs to 1–10. Run `python -m scripts.seed_cities` from backend to update existing validators, indexes and city documents; it upserts configured cities and does not delete weather records. Schemas are in app/models and unique indexes are defined by scripts/create_indexes.py.

|Collection|Unique fields|Other required fields|
|---|---|---|
|cities|city_id|name, state, latitude, longitude|
|weather_records|city_id, timestamp|temperature, humidity, precipitation, wind_speed, surface_pressure, each nullable|
|daily_summary|city_id, date|summary measures below|
|monthly_summary|city_id, year, month|summary measures and rainy_days|
|unusual_weather|city_id, date, event_type|observed_value, threshold, description|

Store timestamps as UTC BSON datetimes. Dates are ISO calendar strings in IST. Summary measures include min_temperature, max_temperature, avg_temperature, total_rainfall, avg_humidity, avg_wind_speed, avg_pressure, valid_record_count, expected_record_count and completeness_percentage.

The read path uses $match on the indexed city and half-open UTC interval. $dateTrunc groups Asia/Kolkata days. $group applies $min, $max, $avg and $sum, counting numeric values separately. $setWindowFields computes trailing daily means and $sort orders results. On-demand calendar rollups use hourly counts as weights. Stored summaries are regenerated separately, so custom filters never overwrite default events.

The separate users collection has a unique normalized email index and no weather references. Initialize it with python -m scripts.init_auth.
