import useAnalytics from "../hooks/useAnalytics";
import Table from "../components/Table";
import Chart from "../charts/SeasonalChart";
import { value } from "../utils/formatters";
export default function Seasonal({ p, enabled, cities, dark, update }) {
  let q = useAnalytics("seasonal", p, enabled),
    chennai = cities.find((c) => c.name === "Chennai"),
    ch = useAnalytics(
      "monthly",
      { ...p, city_id: chennai?.city_id },
      enabled && !!chennai,
    ),
    northeast =
      ch.data?.filter((r) => [10, 11, 12].includes(Number(r.period.slice(5, 7)))) ||
      [],
    northeastRain = northeast.some((r) => r.total_rainfall != null)
      ? northeast.reduce((total, r) => total + (r.total_rainfall || 0), 0)
      : null,
    northeastIncomplete = northeast.some((r) => r.rainfall_incomplete),
    sw =
      ch.data?.filter((r) => [6, 7, 8, 9].includes(Number(r.period.slice(5, 7)))) ||
      [],
    southwestRain = sw.some((r) => r.total_rainfall != null)
      ? sw.reduce((total, r) => total + (r.total_rainfall || 0), 0)
      : null,
    southwestIncomplete = sw.some((r) => r.rainfall_incomplete);
  return (
    <>
      <div>
        <select
          aria-label="Year"
          value={
            p.start_date.slice(0, 4) === p.end_date.slice(0, 4)
              ? p.start_date.slice(0, 4)
              : ""
          }
          onChange={(e) =>
            update({
              start_date: (e.target.value || 2016) + "-01-01",
              end_date: (e.target.value || 2025) + "-12-31",
            })
          }
        >
          <option value="">All years</option>
          {Array.from({ length: 10 }, (_, i) => (
            <option key={i}>{2016 + i}</option>
          ))}
        </select>
      </div>
      <div className="grid">
        <Chart {...{ q, dark }} metric={0} />
        <Chart {...{ q, dark }} metric={2} />
      </div>
      <Table {...{ q, cities }} />
      <section>
        <h2>Chennai · Northeast monsoon</h2>
        <p>
          October–December rainfall {value(northeastRain, "mm")} ·
          June–September {value(southwestRain, "mm")}
        </p>
        <small>
          Selected period only.{" "}
          {northeastIncomplete || southwestIncomplete
            ? "Partial coverage."
            : ""}
        </small>
      </section>
    </>
  );
}
