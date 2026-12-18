# FastAPI reference

See [interactive Swagger](http://127.0.0.1:8000/docs) for the generated schema. The weather routes below use GET. Sign in through the [authentication API](authentication.md) before accessing protected data.

|Path|Purpose|
|---|---|
|/health, /health/db|Process availability and actual Atlas ping|
|/api/cities, /api/cities/{city_id}|Seeded locations|
|/api/locations|Configured coordinates for independent live weather|
|/api/weather/current|Latest valid observation by city_id|
|/api/weather/historical|Hourly records with page, page_size and optional parameter|
|/api/analytics/overview, /api/analytics/data-quality|Coverage and statistics|
|/api/analytics/daily, /api/analytics/monthly, /api/analytics/yearly|Calendar rollups|
|/api/analytics/seasonal|Optional season label|
|/api/analytics/comparison|Repeat city_ids for each city to include|
|/api/analytics/correlation|Temperature paired with parameter|
|/api/analytics/unusual|hot, cold, threshold in mm, search, page, page_size|
|/api/reports/download|CSV kind hourly, daily, monthly, yearly or data-quality|

City IDs are stable: 1 Bengaluru, 2 Chennai, 3 Hyderabad, 4 Mysuru, 5 Mangaluru, 6 Kochi, 7 Thiruvananthapuram, 8 Coimbatore, 9 Madurai and 10 Visakhapatnam. Dates start_date and end_date are inclusive within 2016–2025. Page numbers start at 1, with at most 500 rows. Parameter names are temperature, humidity, precipitation, wind_speed and surface_pressure. Omit parameter to export all measures.

The city-comparison endpoint returns all seeded cities by default. Repeat `city_ids` to select up to ten cities, for example `?city_ids=1&city_ids=4&city_ids=10`.

Example query [Bengaluru sample](http://127.0.0.1:8000/api/analytics/daily?city_id=1&start_date=2016-01-01&end_date=2016-01-07). Invalid filters return 422, missing cities on detail lookup return 404, unavailable current observations return 502 and database failures return 503.

## Interpretation

Completeness is the percentage of expected hours with all five readings. Missing hours and null fields are distinct. A precipitation sum uses observed readings only and is null with no readings. Incomplete totals are flagged. A rainy day has a positive observed total. Aggregated means weight each metric by its own count of valid hours. Daily temperature slope uses least squares in °C per elapsed day. Rolling means cover observed daily averages in the trailing 7 or 30 calendar days within the selection. Pearson uses valid hourly pairs and returns null for insufficient or constant samples. Annual change compares adjacent years within the selection, which can contain partial years.

Winter covers December–February, pre-monsoon March–May, southwest monsoon June–September and post-monsoon October–November. Chennai's October–December monthly totals provide a descriptive northeast monsoon comparison. Default indicators use a daily high at least 38 °C, low at most 15 °C or rain at least 50 mm. These are adjustable academic indicators only.