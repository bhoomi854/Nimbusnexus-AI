import { useState } from "react";
import useAnalytics from "../hooks/useAnalytics";
import Table from "../components/Table";
export default function Unusual({ p, enabled, cities }) {
  const [f, set] = useState({ hot: 38, cold: 15, threshold: 50, search: "" }),
    [page, turn] = useState(1),
    q = useAnalytics("unusual", { ...p, ...f, page, page_size: 25 }, enabled);
  return (
    <>
      <p>
        Academic indicators only. Consult official sources for weather warnings.
      </p>
      <div className="controls">
        {Object.keys(f).map((k, i) => (
          <label key={k}>
            {["Hot °C", "Cold °C", "Rain mm", "Search"][i]}{" "}
            <input
              type={i === 3 ? "search" : "number"}
              value={f[k]}
              onChange={(e) => {
                turn(1);
                set({ ...f, [k]: e.target.value });
              }}
            />
          </label>
        ))}
      </div>
      <Table event {...{ q, cities, page, turn }} />
    </>
  );
}
