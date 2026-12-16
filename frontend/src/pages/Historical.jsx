import { useState } from "react";
import useAnalytics from "../hooks/useAnalytics";
import useWeather from "../hooks/useWeather";
import { history } from "../services/weatherApi";
import { download } from "../services/reportApi";
import Table from "../components/Table";
import Temperature from "../charts/TemperatureChart";
import Rain from "../charts/RainfallChart";
import Humidity from "../charts/HumidityChart";
import Wind from "../charts/WindChart";
import Pressure from "../charts/PressureChart";
import Correlation from "../charts/CorrelationChart";
import { metrics } from "../utils/constants";
export default function Historical({ metric, p, enabled, dark, cities }) {
  const [kind, set] = useState("daily"),
    [page, turn] = useState(1),
    parameter = metrics[metric][0],
    Chart = [Temperature, Humidity, Rain, Wind, Pressure][metric],
    q = useAnalytics(kind, p, enabled),
    records = useWeather(enabled ? history : null, {
      ...p,
      page,
      page_size: 25,
      parameter,
    }),
    corr = useAnalytics(
      "correlation",
      { ...p, parameter: metric ? parameter : "humidity" },
      enabled,
    );
  return (
    <>
      <div className="controls">
        <select
          aria-label="Aggregation"
          value={kind}
          onChange={(e) => set(e.target.value)}
        >
          {["daily", "monthly", "yearly"].map((k) => (
            <option key={k}>{k}</option>
          ))}
        </select>
        {enabled && (
          <a href={download(p, "hourly", parameter)}>Export hourly CSV</a>
        )}
      </div>
      <Chart q={q} dark={dark} rolling={kind === "daily" && !metric} />
      <Correlation q={corr} />
      {kind === "yearly" && <Table {...{ q, cities }} />}
      <Table q={records} {...{ metric, page, turn, cities }} hour />
    </>
  );
}
