import { createContext, useContext, useEffect, useState } from "react";
import { Navigate, useLocation, useNavigate } from "react-router-dom";
import { UserRound, LogOut, X } from "lucide-react";
import api, { submitAuth } from "../services/api";
import AuthPage from "../pages/AuthPage";
import "../styles/auth.css";

const Session = createContext(null);

export function Account() {
  const { user, signOut } = useContext(Session);
  const [busy, setBusy] = useState(false),
    [error, setError] = useState("");
  async function exit() {
    setBusy(true);
    setError("");
    try {
      await signOut();
    } catch {
      setError("Could not sign out. Please retry.");
      setBusy(false);
    }
  }
  return (
    <div className="account">
      <button
        aria-label="User profile"
        onClick={(e) => e.currentTarget.nextElementSibling.showModal()}
      >
        <UserRound />
      </button>
      <dialog aria-label="User profile">
        <div className="heading">
          <h2>My profile</h2>
          <button
            aria-label="Close profile"
            onClick={(e) => e.currentTarget.closest("dialog").close()}
          >
            <X />
          </button>
        </div>
        <p className="identity">{user.name}</p>
        <p>{user.email}</p>
        {error && <p role="alert">{error}</p>}
        <button className="action" disabled={busy} onClick={exit}>
          <LogOut />
          {busy ? "Signing out…" : "Sign out"}
        </button>
      </dialog>
    </div>
  );
}

export default function SessionGate({ children }) {
  const [user, set] = useState(undefined),
    [error, fail] = useState(false),
    [retry, again] = useState(0);
  const location = useLocation(),
    navigate = useNavigate();
  const publicPage = ["/login", "/signup"].includes(location.pathname);
  useEffect(() => {
    let active = true;
    function expire() {
      set(null);
      fail(false);
    }
    function check() {
      api
        .get("/api/auth/me")
        .then((r) => {
          if (active) {
            set(r.data);
            fail(false);
          }
        })
        .catch((e) => {
          if (active) {
            if (e.response?.status === 401) expire();
            else fail(true);
          }
        });
    }
    check();
    window.addEventListener("nimbus:expired", expire);
    window.addEventListener("pageshow", check);
    return () => {
      active = false;
      window.removeEventListener("nimbus:expired", expire);
      window.removeEventListener("pageshow", check);
    };
  }, [retry]);
  useEffect(() => {
    if (!user) return;
    const timer = setTimeout(
      () => set(null),
      Math.max(0, user.expires_at * 1000 - Date.now()),
    );
    function refresh() {
      if (document.visibilityState === "visible") again((x) => x + 1);
    }
    document.addEventListener("visibilitychange", refresh);
    return () => {
      clearTimeout(timer);
      document.removeEventListener("visibilitychange", refresh);
    };
  }, [user]);
  async function signOut() {
    try {
      await submitAuth("logout");
    } catch (e) {
      if (e.response?.status !== 401) throw e;
    }
    set(null);
    navigate("/login", { replace: true });
  }
  if (error)
    return (
      <div className="sessionWait" role="alert">
        Unable to check your session.{" "}
        <button onClick={() => again((x) => x + 1)}>Retry</button>
      </div>
    );
  if (user === undefined)
    return (
      <div className="sessionWait" role="status">
        Checking your session…
      </div>
    );
  if (!user)
    return publicPage ? (
      <AuthPage
        key={location.pathname}
        signup={location.pathname === "/signup"}
        onSuccess={set}
      />
    ) : (
      <Navigate to="/login" state={{ from: location.pathname }} replace />
    );
  if (publicPage) return <Navigate to={location.state?.from || "/"} replace />;
  return (
    <Session.Provider value={{ user, signOut }}>{children}</Session.Provider>
  );
}
