import SessionGate from "./components/Session";
import { createRoot } from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import "@fontsource-variable/inter";
import "./index.css";
import App from "./App";
document.documentElement.dataset.theme =
  localStorage.theme === "dark" ? "dark" : "light";
createRoot(document.getElementById("root")).render(
  <BrowserRouter>
    <SessionGate>
      <App />
    </SessionGate>
  </BrowserRouter>,
);
