import { useState, useEffect } from "react";
import api from "../services/api";
export default function useWeather(url, params = {}, interval = 0) {
  const key = JSON.stringify([url, params]);
  const [s, set] = useState({}),
    [rev, refresh] = useState(0);
  useEffect(() => {
    if (!url) return;
    let ctrl;
    function run() {
      ctrl?.abort();
      ctrl = new AbortController();
      const signal = ctrl.signal;
      api
        .get(url, { params: JSON.parse(key)[1], signal })
        .then((r) => {
          if (!signal.aborted) set({ key, data: r.data });
        })
        .catch((e) => {
          if (!signal.aborted) {
            let msg = e.response?.data?.detail;
            set({
              key,
              error:
                typeof msg === "string"
                  ? msg
                  : e.response
                    ? "Check filters and try again."
                    : "API unreachable or request timed out.",
            });
          }
        });
    }
    run();
    let timer = interval && setInterval(run, interval);
    return () => {
      ctrl.abort();
      clearInterval(timer);
    };
  }, [key, rev, interval, url]);
  return {
    ...(s.key === key ? s : { loading: !!url }),
    retry: () => refresh((x) => x + 1),
  };
}
