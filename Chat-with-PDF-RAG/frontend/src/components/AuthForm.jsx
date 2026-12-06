import { useState } from "react";
import { api, setToken } from "../api.js";

export default function AuthForm({ onAuthed }) {
  const [mode, setMode] = useState("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      if (mode === "register") await api.register(email, password);
      const { access_token } = await api.login(email, password);
      setToken(access_token);
      onAuthed();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  const guest = async () => {
    setError("");
    setBusy(true);
    try {
      const id = crypto.randomUUID().replace(/-/g, "");
      const guestEmail = `guest-${id.slice(0, 12)}@example.com`;
      const guestPassword = id.slice(12, 28) + "Aa1!";
      await api.register(guestEmail, guestPassword);
      const { access_token } = await api.login(guestEmail, guestPassword);
      setToken(access_token);
      onAuthed();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="auth">
      <form onSubmit={submit} className="card">
        <h1>📄 Chat with PDF</h1>
        <p className="muted">{mode === "login" ? "Sign in to continue" : "Create your account"}</p>
        <input type="email" placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} required />
        <input
          type="password"
          placeholder="Password (min 8 characters)"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          minLength={8}
          required
        />
        {error && <div className="error">{error}</div>}
        <button disabled={busy}>{busy ? "Please wait…" : mode === "login" ? "Sign in" : "Sign up"}</button>
        <button type="button" className="link" onClick={() => setMode(mode === "login" ? "register" : "login")}>
          {mode === "login" ? "No account? Sign up" : "Have an account? Sign in"}
        </button>
        <button type="button" className="link" disabled={busy} onClick={guest}>
          Try demo (no sign-up)
        </button>
      </form>
    </div>
  );
}
