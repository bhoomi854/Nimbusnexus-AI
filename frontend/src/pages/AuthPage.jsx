import { useState } from "react";
import { Link, useLocation } from "react-router-dom";
import {
  Eye,
  EyeOff,
  ArrowRight,
  Mail,
  LockKeyhole,
  UserRound,
} from "lucide-react";
import Theme from "../components/ThemeToggle";
import { submitAuth } from "../services/api";

function Field({ name, label, Icon, type = "text", autoComplete, signup }) {
  const [show, toggle] = useState(false),
    masked = type === "password";
  return (
    <label>
      {label}
      <span className="authField">
        <Icon />
        <input
          required
          name={name}
          autoComplete={autoComplete}
          type={masked && show ? "text" : type}
          minLength={masked && signup ? 15 : name === "name" ? 2 : 1}
          maxLength={masked ? 128 : name === "name" ? 100 : 254}
        />
        {masked && (
          <button
            type="button"
            aria-label={(show ? "Hide " : "Show ") + label.toLowerCase()}
            aria-pressed={show}
            onClick={() => toggle(!show)}
          >
            {show ? <EyeOff /> : <Eye />}
          </button>
        )}
      </span>
    </label>
  );
}
export default function AuthPage({ signup, onSuccess }) {
  const [error, setError] = useState(""),
    [busy, setBusy] = useState(false),
    [dark, setDark] = useState(localStorage.theme === "dark");
  const location = useLocation();
  function theme() {
    const mode = dark ? "light" : "dark";
    localStorage.theme = mode;
    document.documentElement.dataset.theme = mode;
    setDark(!dark);
  }
  async function submit(event) {
    event.preventDefault();
    if (busy) return;
    const fields = Object.fromEntries(new FormData(event.currentTarget));
    if (signup && fields.password !== fields.confirm_password) {
      setError("Passwords do not match.");
      return;
    }
    if (
      signup &&
      (!fields.password.trim() || new Set(fields.password).size < 3)
    ) {
      setError("Choose a more varied passphrase.");
      return;
    }
    setError("");
    setBusy(true);
    try {
      onSuccess(await submitAuth(signup ? "signup" : "login", fields));
    } catch (e) {
      let message = e.response?.data?.detail;
      setError(
        typeof message === "string"
          ? message
          : "Unable to reach the service. Please try again.",
      );
      setBusy(false);
    }
  }
  return (
    <div className="authView">
      <div className="authTop">
        <img width="40" src="/logo.svg" alt="" />
        <b>
          NimbusNexus <em>AI</em>
        </b>
        <Theme dark={dark} toggle={theme} />
      </div>
      <section className="authCard">
        <small>WEATHER & CLIMATE INTELLIGENCE</small>
        <h1>{signup ? "Create your account" : "Welcome back"}</h1>
        <p>
          {signup
            ? "Explore weather patterns across South India."
            : "Sign in to your weather dashboard."}
        </p>
        <form onSubmit={submit} aria-busy={busy}>
          {signup && (
            <Field
              name="name"
              label="Full name"
              Icon={UserRound}
              autoComplete="name"
            />
          )}
          <Field
            name="email"
            label="Email address"
            type="email"
            Icon={Mail}
            autoComplete="username"
          />
          <Field
            name="password"
            label="Password"
            type="password"
            Icon={LockKeyhole}
            signup={signup}
            autoComplete={signup ? "new-password" : "current-password"}
          />
          {signup && (
            <>
              <small>Use a passphrase of 15–128 characters.</small>
              <Field
                name="confirm_password"
                label="Confirm password"
                type="password"
                Icon={LockKeyhole}
                signup
                autoComplete="new-password"
              />
            </>
          )}
          {error && <div role="alert">{error}</div>}
          <button disabled={busy} className="action">
            {busy ? "Please wait…" : signup ? "Create account" : "Sign in"}
            <ArrowRight />
          </button>
        </form>
        <div className="authSwitch">
          {signup ? "Already have an account?" : "New to NimbusNexus AI?"}{" "}
          <Link to={signup ? "/login" : "/signup"} state={location.state}>
            {signup ? "Sign in" : "Create account"}
          </Link>
        </div>
      </section>
      <small>Beyond Weather. Into Intelligence.</small>
    </div>
  );
}
