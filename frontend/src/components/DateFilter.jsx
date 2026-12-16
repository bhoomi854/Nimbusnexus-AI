export default function Dates({ p, update }) {
  return ["start_date", "end_date"].map((k, i) => (
    <label key={k}>
      {i ? "To" : "From"}{" "}
      <input
        type="date"
        min="2016-01-01"
        max="2025-12-31"
        value={p[k]}
        onChange={(e) => update({ [k]: e.target.value })}
      />
    </label>
  ));
}
