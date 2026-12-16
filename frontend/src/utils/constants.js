import {
  LayoutDashboard,
  CloudSun,
  ChartNoAxesCombined,
  Columns3,
  Leaf,
  TriangleAlert,
  FileChartColumn,
  Info,
  Thermometer,
  Droplets,
  CloudRain,
  Wind,
  Gauge,
} from "lucide-react";
export const pages = [
  "Dashboard",
  "Current Weather",
  "Historical Analysis",
  "City Comparison",
  "Seasonal Analysis",
  "Unusual Weather",
  "Reports",
  "About",
];
export const icons = [
  LayoutDashboard,
  CloudSun,
  ChartNoAxesCombined,
  Columns3,
  Leaf,
  TriangleAlert,
  FileChartColumn,
  Info,
];
export const paths = [
  "/",
  "/current",
  "/historical",
  "/comparison",
  "/seasonal",
  "/unusual",
  "/reports",
  "/about",
];
export const metrics = [
  ["temperature", "Temperature", "°C", "avg_temperature", Thermometer],
  ["humidity", "Humidity", "%", "avg_humidity", Droplets],
  ["precipitation", "Rainfall", "mm", "total_rainfall", CloudRain],
  ["wind_speed", "Wind speed", "km/h", "avg_wind_speed", Wind],
  ["surface_pressure", "Pressure", "hPa", "avg_pressure", Gauge],
];
