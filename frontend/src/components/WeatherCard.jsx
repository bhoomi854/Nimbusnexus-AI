import {
  CloudSun,
  CloudRain,
  Sun,
  CloudLightning,
  CloudFog,
  Cloud,
} from "lucide-react";
import { metrics } from "../utils/constants";
import { value, stamp } from "../utils/formatters";
import State from "./EmptyState";
export default function Weather({ city, q, details = false }) {
  let t = q.data?.condition || "",
    Icon = /rain|drizzle/i.test(t)
      ? CloudRain
      : /thunder/i.test(t)
        ? CloudLightning
        : /fog/i.test(t)
          ? CloudFog
          : t === "Clear sky"
            ? Sun
            : t === "Overcast"
              ? Cloud
              : CloudSun;
  return (
    <section className="weather">
      <h2>
        {city?.name} <small>{city?.state}</small>
      </h2>
      <State q={q}>
        {(r) => (
          <>
            <div className="sky">
              <div>
                <strong>{value(r.temperature, "°C")}</strong>
                {r.condition}
              </div>
              <Icon />
            </div>
            {metrics.slice(details ? 1 : 4).map(([k, n, u, , I]) => (
              <div className="reading" key={k}>
                <I />
                {n}
                <b>{value(r[k], u)}</b>
              </div>
            ))}
            <small>{stamp(r.timestamp)}</small>
          </>
        )}
      </State>
    </section>
  );
}
