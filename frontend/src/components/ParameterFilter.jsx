import { metrics } from "../utils/constants";
export default function Parameter({ metric, change }) {
  return (
    <select
      aria-label="Weather parameter"
      value={metric}
      onChange={(e) => change(+e.target.value)}
    >
      {metrics.map((m, i) => (
        <option key={i} value={i}>
          {m[1]}
        </option>
      ))}
    </select>
  );
}
