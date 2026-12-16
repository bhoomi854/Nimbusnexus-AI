import { useState } from "react";
import Weather from "../components/WeatherCard";
import useWeather from "../hooks/useWeather";
import { live } from "../services/weatherApi";
import Parameter from "../components/ParameterFilter";
import Comparison from "../charts/ComparisonChart";
import { metrics } from "../utils/constants";

export default function Current({ city, cities, dark }) {
  const [metric, change] = useState(0);
  const first = useWeather(
    cities[0] ? live : null,
    { city_id: cities[0]?.city_id },
    300000,
  );
  const second = useWeather(
    cities[1] ? live : null,
    { city_id: cities[1]?.city_id },
    300000,
  );
  const third = useWeather(
    cities[2] ? live : null,
    { city_id: cities[2]?.city_id },
    300000,
  );
  const cards = cities.map((c, i) => ({
    city: c,
    query: [first, second, third][i],
  }));
  const readings = cards.map((c) => c.query.data);
  const ready = readings.length === 3 && readings.every(Boolean);
  const aligned = ready && new Set(readings.map((r) => r.timestamp)).size === 1;
  const [field, label, , key] = metrics[metric];
  const data = aligned
    ? readings.map((r) => ({ city_id: r.city_id, [key]: r[field], records: 1 }))
    : [];
  return (
    <>
      <h2>Current conditions · {city?.name} selected</h2>
      <div className="grid three">
        {cards
          .sort((a, b) => Number(b.city === city) - Number(a.city === city))
          .map((c) => (
            <Weather key={c.city.city_id} city={c.city} q={c.query} details />
          ))}
      </div>
      <div className="heading">
        <h2>Live city comparison</h2>
        <Parameter {...{ metric, change }} />
      </div>
      {aligned ? (
        <Comparison
          q={{ data }}
          {...{ cities, dark, metric }}
          title={label + " by city"}
        />
      ) : (
        <p role="status">
          {ready
            ? "Observation times differ. Refresh to compare matching times."
            : "Comparison requires a current reading from all three cities."}
        </p>
      )}
    </>
  );
}
