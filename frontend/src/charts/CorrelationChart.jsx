import State from "../components/EmptyState";
export default function Correlation({ q }) {
  return (
    <section>
      <h2>Pearson correlation with temperature</h2>
      <State q={q}>
        {(r) => (
          <p>
            {r.parameter} ·{" "}
            {r.pearson == null ? "Undefined" : r.pearson.toFixed(4)} · {r.pairs}{" "}
            paired observations
          </p>
        )}
      </State>
    </section>
  );
}
