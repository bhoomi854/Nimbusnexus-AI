import { NavLink } from "react-router-dom";
import { pages, paths, icons } from "../utils/constants";
import { PanelLeftClose, PanelLeftOpen } from "lucide-react";
export default function Sidebar({ compact, toggle, close }) {
  return (
    <aside>
      <header>
        <img width="40" src="/logo.svg" />
        <b>
          NimbusNexus <em>AI</em>
        </b>
      </header>
      <nav>
        {pages.map((n, i) => {
          let Icon = icons[i];
          return (
            <div key={n}>
              {[0, 2, 6].includes(i) && (
                <small>
                  {i === 0 ? "Workspace" : i === 2 ? "Analytics" : "Resources"}
                </small>
              )}
              <NavLink title={n} to={paths[i]} onClick={close}>
                <Icon />
                <span>{n}</span>
              </NavLink>
            </div>
          );
        })}
      </nav>
      <footer>
        <span>
          Beyond Weather.
          <br />
          Into Intelligence.
        </span>
        <button onClick={toggle} aria-label="Collapse sidebar">
          {compact ? <PanelLeftOpen /> : <PanelLeftClose />}
        </button>
      </footer>
    </aside>
  );
}
