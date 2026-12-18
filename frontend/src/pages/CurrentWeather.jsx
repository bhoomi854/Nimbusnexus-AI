import { useCallback, useEffect, useState } from "react";
import Weather from "../components/WeatherCard";
import useWeather from "../hooks/useWeather";
import { live } from "../services/weatherApi";
import Parameter from "../components/ParameterFilter";
import Comparison from "../charts/ComparisonChart";
import { metrics } from "../utils/constants";

function CurrentCity({ city, report }) {
  const query = useWeather(live, { city_id: city.city_id }, 300000);
  useEffect(() => {
    report(city.city_id, query.error ? null : query.data);
  }, [city.city_id, query.data, query.error, report]);
  return <Weather city={city} q={query} details />;
}

export default function Current({ city, cities, dark }) {
  const [metric, change] = useState(0),
    [readingsByCity, setReadings] = useState({});
  const report = useCallback((id, reading) => {
    setReadings((current) =>
      current[id] === reading ? current : { ...current, [id]: reading },
    );
  }, []);
  const readings = cities.map((c) => readingsByCity[c.city_id]),
    ready = readings.length > 0 && readings.every(Boolean);
  const aligned = ready && new Set(readings.map((r) => r.timestamp)).size === 1;
  const [field, label, , key] = metrics[metric];
  const data = aligned
    ? readings.map((r) => ({ city_id: r.city_id, [key]: r[field], records: 1 }))
    : [];
  return (
    <>
      <h2>Current conditions · {city?.name} selected</h2>
      <div className="grid three">
        {[...cities]
          .sort((a, b) => Number(b === city) - Number(a === city))
          .map((c) => (
            <CurrentCity key={c.city_id} city={c} report={report} />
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
            : "Comparison requires a current reading from all ten cities."}
        </p>
      )}
    </>
  );
}
