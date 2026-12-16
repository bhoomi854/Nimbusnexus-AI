import { download } from "../services/reportApi";
import { metrics } from "../utils/constants";
import State from "../components/EmptyState";
import { value } from "../utils/formatters";
import useAnalytics from "../hooks/useAnalytics";
export default function Reports({ p, enabled, cities, metric, city }) {
  const q = useAnalytics("overview", p, enabled);
  return (
    <>
      <h2>
        {city?.name} · {p.start_date} — {p.end_date}
      </h2>
      <State q={q}>
        {([r]) => (
          <section className="summary">
            <h2>Analytics summary</h2>
            <p>
              {r.records.toLocaleString()} recorded hours ·{" "}
              {r.completeness_percentage}% complete
            </p>
            {metrics.map((m) => (
              <p key={m[0]}>
                {m[1]} · {value(r[m[3]], m[2])}
              </p>
            ))}
            <p>
              Range · {value(r.min_temperature, "°C")} to{" "}
              {value(r.max_temperature, "°C")}
            </p>
            <p>
              {r.rainy_days} rainy days{" "}
              {r.rainfall_incomplete ? " · Incomplete rainfall coverage" : ""}
            </p>
          </section>
        )}
      </State>
      {q.data?.[0]?.records > 0 && (
        <section className="controls">
          {["hourly", "daily", "monthly", "yearly", "data-quality"].map((k) => (
            <a key={k} href={download(p, k, metrics[metric][0])}>
              {k} CSV
            </a>
          ))}
          <button onClick={() => window.print()}>Print summary</button>
        </section>
      )}
    </>
  );
}
