import { value } from "../utils/formatters";
export default function Stat({ m, data }) {
  let [k, name, unit, , Icon] = m;
  return (
    <section className={"stat " + k}>
      <div>
        <small>{name}</small>
        <strong>{value(data?.[k], unit)}</strong>
      </div>
      <i>
        <Icon />
      </i>
    </section>
  );
}
