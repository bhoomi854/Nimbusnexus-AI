export default function City({ cities, id, choose }) {
  return (
    <select
      aria-label="Selected city"
      disabled={!cities.length}
      value={id}
      onChange={(e) => choose(+e.target.value)}
    >
      {cities.map((c) => (
        <option value={c.city_id} key={c.city_id}>
          {c.name}
        </option>
      ))}
    </select>
  );
}
