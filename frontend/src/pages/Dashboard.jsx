import useAnalytics from "../hooks/useAnalytics";
import Stat from "../components/StatCard";
import Weather from "../components/WeatherCard";
import State from "../components/EmptyState";
import Quality from "../components/DataQualityBadge";
import Temperature from "../charts/TemperatureChart";
import Rain from "../charts/RainfallChart";
import Comparison from "../charts/ComparisonChart";
import { metrics } from "../utils/constants";
import { value } from "../utils/formatters";
export default function Dashboard({ live, city, p, enabled, cities, dark }) {
  const monthly = useAnalytics("monthly", p, enabled),
    compare = useAnalytics("comparison", p, enabled),
    overview = useAnalytics("overview", p, enabled),
    season = useAnalytics("seasonal", p, enabled),
    events = useAnalytics("unusual", { ...p, page_size: 3 }, enabled);
  return (
    <>
      <div className="heading">
        <h2>{city?.name} · Current conditions</h2>
        <small>Open-Meteo</small>
      </div>
      <div className="grid four">
        {metrics.slice(0, 4).map((m) => (
          <Stat key={m[0]} m={m} data={live.data} />
        ))}
      </div>
      <div className="grid wide">
        <Temperature title="Temperature trend" q={monthly} dark={dark} />
        <Weather q={live} city={city} />
      </div>
      <div className="grid">
        <Rain title="Monthly rainfall" q={monthly} dark={dark} />
        <Comparison
          title="Mean temperature by city"
          q={compare}
          cities={cities}
          dark={dark}
        />
      </div>
      <div className="grid three">
        <section>
          <h2>Data coverage</h2>
          <State q={overview}>
            {([r]) => (
              <>
                <strong>{value(r.records)}</strong>
                <p>of {value(r.expected_record_count)} hours</p>
                <Quality r={r} />
              </>
            )}
          </State>
        </section>
        <section>
          <h2>Seasonal averages</h2>
          <State q={season}>
            {(rows) =>
              rows.map((r) => (
                <p key={r.period}>
                  {r.period} · {value(r.avg_temperature, "°C")}
                </p>
              ))
            }
          </State>
        </section>
        <section>
          <h2>Recent indicators</h2>
          <State q={events}>
            {(rows) =>
              rows.map((r) => (
                <p key={r.date + r.event_type}>
                  {r.date} · {r.event_type}
                </p>
              ))
            }
          </State>
        </section>
      </div>
    </>
  );
}
