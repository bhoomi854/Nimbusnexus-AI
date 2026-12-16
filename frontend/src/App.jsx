import { useState } from "react";
import { useLocation, Navigate } from "react-router-dom";
import { pages, paths } from "./utils/constants";
import Layout from "./components/Layout";
import Dates from "./components/DateFilter";
import Parameter from "./components/ParameterFilter";
import useWeather from "./hooks/useWeather";
import { live } from "./services/weatherApi";
import "./App.css";
import Page0 from "./pages/Dashboard";
import Page1 from "./pages/CurrentWeather";
import Page2 from "./pages/Historical";
import Page3 from "./pages/Comparison";
import Page4 from "./pages/Seasonal";
import Page5 from "./pages/UnusualWeather";
import Page6 from "./pages/Reports";
import Page7 from "./pages/About";
export default function App() {
  const index = paths.indexOf(useLocation().pathname),
    [dark, setDark] = useState(localStorage.theme === "dark"),
    [id, choose] = useState(1),
    [metric, change] = useState(0),
    [dates, set] = useState({
      start_date: "2016-01-01",
      end_date: "2025-12-31",
    }),
    [version, bump] = useState(0);
  document.documentElement.dataset.theme = dark ? "dark" : "light";
  const api = useWeather("/health", {}, 60000),
    db = useWeather("/health/db", {}, 60000),
    locations = useWeather(
      db.data ? "/api/cities" : "/api/locations",
      {},
      60000,
    ),
    weather = useWeather(live, { city_id: id }, 300000);
  const cities = locations.data || [],
    city = cities.find((c) => c.city_id === id),
    p = { city_id: id, ...dates },
    valid =
      p.start_date >= "2016-01-01" &&
      p.end_date <= "2025-12-31" &&
      p.start_date <= p.end_date,
    enabled = !!db.data && !!city && valid;
  const Page = [Page0, Page1, Page2, Page3, Page4, Page5, Page6, Page7][index];
  if (!Page) return <Navigate to="/" replace />;
  function refresh() {
    [api, db, locations, weather].forEach((q) => q.retry());
    bump((v) => v + 1);
  }
  function toggle() {
    localStorage.theme = dark ? "light" : "dark";
    setDark(!dark);
  }
  function update(x) {
    set({ ...dates, ...x });
  }
  return (
    <Layout
      {...{ api, db, cities, id, choose, dark, refresh, toggle }}
      live={weather}
      title={pages[index]}
    >
      {index !== 7 &&
      ((!api.data && !api.loading) ||
        locations.error ||
        (locations.data && !cities.length)) ? (
        <div role="alert">
          Check the API connection and city initialization.{" "}
          <button onClick={refresh}>Retry</button>
        </div>
      ) : null}
      {![1, 7].includes(index) && (
        <>
          <div className="controls">
            <Dates {...{ p, update }} />
            {[2, 3, 6].includes(index) && <Parameter {...{ metric, change }} />}
          </div>
          {!valid ? (
            <div role="alert">Select an ordered range within 2016–2025.</div>
          ) : (
            !db.data && (
              <div className="notice">
                {db.loading
                  ? "Checking archive…"
                  : "Archive offline · Connect MongoDB Atlas to view historical data."}
                <button onClick={refresh}>Retry</button>
              </div>
            )
          )}
        </>
      )}
      <Page
        key={JSON.stringify([p, version, metric])}
        {...{ city, cities, p, metric, enabled, dark, update }}
        live={weather}
      />
    </Layout>
  );
}
