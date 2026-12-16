import { ChartNoAxesCombined } from "lucide-react";
import Loading from "./Loading";
import ErrorMessage from "./ErrorMessage";
export default function State({ q, children }) {
  if (q.loading) return <Loading />;
  if (q.error) return <ErrorMessage q={q} />;
  const data = q.data?.items || q.data;
  if (!data || (Array.isArray(data) && !data.some((r) => r.records !== 0)))
    return (
      <div className="empty">
        <ChartNoAxesCombined />{" "}
        {data
          ? q.data?.items
            ? "No matching records"
            : "No records for this period"
          : "Historical data unavailable"}
      </div>
    );
  return children(data);
}
