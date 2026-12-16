import { lazy, Suspense } from "react";
import Loading from "../components/Loading";
const Line = lazy(() => import("./Plot").then((m) => ({ default: m.Line })));
const Bar = lazy(() => import("./Plot").then((m) => ({ default: m.Bar })));
import State from "../components/EmptyState";
import { metrics } from "../utils/constants";
export default function Chart({
  q,
  metric = 0,
  title,
  bar = false,
  cities,
  rolling = false,
  dark,
}) {
  const [, name, u, k] = metrics[metric],
    Component = bar ? Bar : Line,
    color = ["#0d9488", "#6366e4", "#0284c7", "#9b63cb", "#e08c2f"][metric],
    text = dark ? "#bccada" : "#57677d";
  return (
    <section>
      <h2>
        {title || name} <small>{u}</small>
      </h2>
      <State q={q}>
        {(rows) =>
          rows.some((r) => r[k] != null) ? (
            <div className="plot">
              <Suspense fallback={<Loading />}>
                <Component
                  aria-label={title || name}
                  data={{
                    labels: rows.map((r) =>
                      cities
                        ? cities.find((c) => c.city_id === r.city_id)?.name
                        : r.period,
                    ),
                    datasets: [
                      {
                        label: name,
                        data: rows.map((r) => r[k]),
                        borderColor: color,
                        backgroundColor: bar ? color : color + "19",
                        fill: !bar,
                        borderWidth: 2,
                        borderRadius: 5,
                        maxBarThickness: 52,
                        tension: 0.26,
                        pointRadius: rows.length < 20 ? 3 : 0,
                      },
                      ...(rolling
                        ? [7, 30].map((n, i) => ({
                            label: n + " day mean",
                            data: rows.map((r) => r["rolling_" + n]),
                            borderColor: i ? "#ec9236" : "#818cf8",
                            borderWidth: 2,
                            pointRadius: 0,
                          }))
                        : []),
                    ],
                  }}
                  options={{
                    animation: false,
                    maintainAspectRatio: false,
                    interaction: { mode: "index", intersect: false },
                    plugins: {
                      legend: { display: rolling, labels: { color: text } },
                      tooltip: {
                        callbacks: {
                          label: (c) =>
                            c.dataset.label + " " + c.formattedValue + " " + u,
                        },
                      },
                    },
                    scales: {
                      x: {
                        ticks: {
                          color: text,
                          maxTicksLimit: 7,
                          maxRotation: 0,
                        },
                        grid: { display: false },
                      },
                      y: {
                        beginAtZero: bar,
                        ticks: { color: text },
                        grid: { color: text + "20" },
                      },
                    },
                  }}
                />
              </Suspense>
            </div>
          ) : (
            <p>No valid {name.toLowerCase()} readings.</p>
          )
        }
      </State>
      {metric === 2 && q.data?.some((r) => r.rainfall_incomplete) && (
        <small>Partial rainfall totals · missing hours excluded</small>
      )}
    </section>
  );
}
