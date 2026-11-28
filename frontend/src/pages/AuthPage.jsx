import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api, setToken } from "../api";

// One form used for both /login and /signup.
export default function AuthPage({ mode, onAuth }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const navigate = useNavigate();

  const submit = async (e) => {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      if (mode === "signup") await api.signup(username, password);
      const { access_token } = await api.login(username, password);
      setToken(access_token);
      onAuth(await api.me());
      navigate("/tasks");
    } catch (err) {
      setError(err.message);
      setBusy(false);
    }
  };

  return (
    <form onSubmit={submit} className="box">
      <h2>{mode === "signup" ? "Sign up" : "Log in"}</h2>
      {error && <p className="error">{error}</p>}
      <input placeholder="Username" value={username} onChange={(e) => setUsername(e.target.value)} minLength={3} required />
      <input type="password" placeholder="Password (min 6 characters)" value={password} onChange={(e) => setPassword(e.target.value)} minLength={6} required />
      <button disabled={busy}>{busy ? "Please wait..." : mode === "signup" ? "Sign up" : "Log in"}</button>
      {mode === "login" && <p>Demo account: alice / password123</p>}
    </form>
  );
}
