import useWeather from "./useWeather";
import { analytics } from "../services/analyticsApi";
export default function useAnalytics(kind, p, enabled) {
  return useWeather(enabled ? analytics(kind) : null, p);
}
