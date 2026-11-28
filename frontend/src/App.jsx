import { useEffect, useState } from "react";
import { Link, Navigate, Outlet, Route, Routes } from "react-router-dom";
import { api, clearToken, getToken } from "./api";
import AuthPage from "./pages/AuthPage";
import Profile from "./pages/Profile";
import Tasks from "./pages/Tasks";

export default function App() {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(Boolean(getToken())); // checking a saved token

  useEffect(() => {
    if (!getToken()) return;
    api.me().then(setUser).catch(() => clearToken()).finally(() => setLoading(false));
  }, []);

  const logout = () => {
    clearToken();
    setUser(null);
  };

  if (loading) return <p className="container">Loading...</p>;

  return (
    <>
      <nav className="nav">
        <b>Task Tracker</b>
        {user ? (
          <>
            <Link to="/tasks">My tasks</Link>
            <Link to="/profile">Profile</Link>
            <button onClick={logout}>Log out</button>
          </>
        ) : (
          <>
            <Link to="/login">Log in</Link>
            <Link to="/signup">Sign up</Link>
          </>
        )}
      </nav>
      <div className="container">
        <Routes>
          <Route path="/login" element={<AuthPage mode="login" onAuth={setUser} />} />
          <Route path="/signup" element={<AuthPage mode="signup" onAuth={setUser} />} />
          {/* protected routes: only for logged-in users */}
          <Route element={user ? <Outlet /> : <Navigate to="/login" replace />}>
            <Route path="/tasks" element={<Tasks />} />
            <Route path="/profile" element={<Profile user={user} onUserChange={setUser} />} />
          </Route>
          <Route path="*" element={<Navigate to="/tasks" replace />} />
        </Routes>
      </div>
    </>
  );
}
