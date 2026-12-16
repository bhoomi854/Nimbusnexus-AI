import useAnalytics from "../hooks/useAnalytics";
import Table from "../components/Table";
import Chart from "../charts/SeasonalChart";
import { value } from "../utils/formatters";
export default function Seasonal({ p, enabled, cities, dark, update }) {
  let q = useAnalytics("seasonal", p, enabled),
    ch = useAnalytics(
      "seasonal",
      { ...p, city_id: cities.find((c) => c.name === "Chennai")?.city_id },
      enabled && !!cities.length,
    ),
    post = ch.data?.find((r) => r.period === "Post-monsoon"),
    sw = ch.data?.find((r) => r.period === "Southwest monsoon");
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
          October–December rainfall {value(post?.total_rainfall, "mm")} ·
          June–September {value(sw?.total_rainfall, "mm")}
        </p>
        <small>
          Selected period only.{" "}
          {post?.rainfall_incomplete || sw?.rainfall_incomplete
            ? "Partial coverage."
            : ""}
        </small>
      </section>
    </>
  );
}
