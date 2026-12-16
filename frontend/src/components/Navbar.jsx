import { Account } from "./Session";
import City from "./CityFilter";
import Theme from "./ThemeToggle";
import { Menu, MapPin, RefreshCw } from "lucide-react";
import { stamp } from "../utils/formatters";
export default function Navbar({
  title,
  open,
  dark,
  toggle,
  cities,
  id,
  choose,
  db,
  live,
  api,
  refresh,
}) {
  return (
    <header className="bar">
      <button className="mobile" aria-label="Menu" onClick={open}>
        <Menu />
      </button>
      <h1>{title}</h1>
      <div className="status">
        <span className={api.data ? "ok" : ""}>
          {api.data ? "API online" : api.loading ? "Connecting" : "API offline"}
        </span>{" "}
        ·{" "}
        {db.data
          ? "Atlas connected"
          : db.loading
            ? "Checking Atlas"
            : "Atlas offline"}
        <div>Observed {stamp(live.data?.timestamp)}</div>
      </div>
      <div className="row">
        <MapPin />
        <City {...{ cities, id, choose }} />
        <button aria-label="Refresh data" onClick={refresh}>
          <RefreshCw />
        </button>
        <Theme {...{ dark, toggle }} />
        <Account />
      </div>
    </header>
  );
}
