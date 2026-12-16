export default function Quality({ r }) {
  return (
    <span className="badge">
      {r.completeness_percentage}% complete{" "}
      {r.rainfall_incomplete ? " · Partial rainfall" : ""}
    </span>
  );
}
