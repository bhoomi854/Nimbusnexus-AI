import { Moon, Sun } from "lucide-react";
export default function Theme({ dark, toggle }) {
  return (
    <button aria-label="Switch theme" onClick={toggle}>
      {dark ? <Sun /> : <Moon />}
    </button>
  );
}
