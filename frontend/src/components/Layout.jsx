import { useState } from "react";
import Sidebar from "./Sidebar";
import Navbar from "./Navbar";
export default function Layout({ children, ...props }) {
  const [compact, set] = useState(localStorage.compact === "true"),
    [open, show] = useState(false);
  return (
    <div className={(open ? "open " : "") + (compact ? "compact" : "")}>
      <Sidebar
        compact={compact}
        toggle={() => {
          localStorage.compact = !compact;
          set(!compact);
        }}
        close={() => show(false)}
      />
      {open && (
        <button
          className="shade"
          aria-label="Close menu"
          onClick={() => show(false)}
        />
      )}
      <main>
        <Navbar {...props} open={() => show(true)} />
        <article>
          {children}
          <footer>
            Weather data by <a href="https://open-meteo.com/">Open-Meteo</a> ·
            Asia/Kolkata · South India
          </footer>
        </article>
      </main>
    </div>
  );
}
