import State from "./EmptyState";
import { metrics } from "../utils/constants";
import { value, stamp } from "../utils/formatters";
import Quality from "./DataQualityBadge";
export default function Table({ q, cities, event, hour, metric, page, turn }) {
  return (
    <section>
      <h2>
        {event ? "Indicators" : hour ? "Hourly readings" : "Statistics"}{" "}
        <small>{q.data?.total}</small>
      </h2>
      <State q={q}>
        {(rows) => (
          <div className="scroll">
            <table>
              <thead>
                <tr>
                  {(event
                    ? [
                        "Date",
                        "City",
                        "Event",
                        "Observed",
                        "Threshold",
                        "Explanation",
                      ]
                    : hour
                      ? ["Time (IST)", metrics[metric][1]]
                      : [
                          "City",
                          "Period",
                          "Min °C",
                          "Max °C",
                          ...metrics.map((m) => m[1] + " " + m[2]),
                          "Rainy days",
                          "Records",
                          "Quality",
                          "Yearly Δ °C",
                          "Slope °C/day",
                        ]
                  ).map((k) => (
                    <th key={k}>{k}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {rows.map((r, i) => {
                  let name = cities.find((c) => c.city_id === r.city_id)?.name;
                  return (
                    <tr key={i}>
                      {(event
                        ? [
                            r.date,
                            name,
                            r.event_type,
                            r.observed_value,
                            r.threshold,
                            r.description,
                          ]
                        : hour
                          ? [
                              stamp(r.timestamp) +
                                " " +
                                r.timestamp.slice(0, 4),
                              value(r[metrics[metric][0]], metrics[metric][2]),
                            ]
                          : [
                              name,
                              r.period,
                              value(r.min_temperature),
                              value(r.max_temperature),
                              ...metrics.map((m) => value(r[m[3]])),
                              r.rainy_days,
                              r.records,
                              <Quality r={r} />,
                              value(r.temperature_change),
                              r.slope_per_day?.toFixed(6) ?? "—",
                            ]
                      ).map((x, j) => (
                        <td key={j}>{x}</td>
                      ))}
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </State>
      {turn && (
        <footer>
          <button disabled={page <= 1} onClick={() => turn(page - 1)}>
            Previous
          </button>{" "}
          Page {page}{" "}
          <button
            disabled={!(q.data?.total > page * 25)}
            onClick={() => turn(page + 1)}
          >
            Next
          </button>
        </footer>
      )}
    </section>
  );
}
