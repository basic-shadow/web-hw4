import { useState } from "react";
import { api } from "../api";

export default function Profile({ user, onUserChange }) {
  const [username, setUsername] = useState(user.username);
  const [usernameMsg, setUsernameMsg] = useState("");
  const [current, setCurrent] = useState("");
  const [next, setNext] = useState("");
  const [passwordMsg, setPasswordMsg] = useState("");

  const saveUsername = async (e) => {
    e.preventDefault();
    try {
      onUserChange(await api.updateUsername(username));
      setUsernameMsg("Username updated.");
    } catch (err) {
      setUsernameMsg(err.message);
    }
  };

  const savePassword = async (e) => {
    e.preventDefault();
    try {
      await api.changePassword(current, next);
      setCurrent("");
      setNext("");
      setPasswordMsg("Password changed.");
    } catch (err) {
      setPasswordMsg(err.message);
    }
  };

  return (
    <>
      <h2>Profile</h2>
      <p>ID: {user.id}<br />Username: {user.username}<br />Member since: {new Date(user.created_at).toLocaleDateString()}</p>

      <form onSubmit={saveUsername} className="box">
        <h3>Update username</h3>
        <input value={username} onChange={(e) => setUsername(e.target.value)} minLength={3} required />
        <button>Save</button>
        {usernameMsg && <p>{usernameMsg}</p>}
      </form>

      <form onSubmit={savePassword} className="box">
        <h3>Change password</h3>
        <input type="password" placeholder="Current password" value={current} onChange={(e) => setCurrent(e.target.value)} required />
        <input type="password" placeholder="New password (min 6)" value={next} onChange={(e) => setNext(e.target.value)} minLength={6} required />
        <button>Change password</button>
        {passwordMsg && <p>{passwordMsg}</p>}
      </form>
    </>
  );
}
