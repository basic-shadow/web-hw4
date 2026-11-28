import { useEffect, useState } from "react";
import { api } from "../api";

const STATUSES = ["todo", "in_progress", "done"];

// Protected REST feature: create, read, update and delete my own tasks (with tags).
export default function Tasks() {
  const [tasks, setTasks] = useState([]);
  const [tags, setTags] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [title, setTitle] = useState("");
  const [tagIds, setTagIds] = useState([]);

  const load = async () => {
    try {
      const [t, g] = await Promise.all([api.myTasks(), api.tags()]);
      setTasks(t);
      setTags(g);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };
  useEffect(() => { load(); }, []);

  // run an API call, then reload the list
  const run = async (call) => {
    setError("");
    try {
      await call();
      await load();
    } catch (err) {
      setError(err.message);
    }
  };

  const add = (e) => {
    e.preventDefault();
    run(async () => {
      await api.createTask({ title, tag_ids: tagIds });
      setTitle("");
      setTagIds([]);
    });
  };

  const toggleTag = (id) => setTagIds(tagIds.includes(id) ? tagIds.filter((x) => x !== id) : [...tagIds, id]);

  const rename = (task) => {
    const newTitle = window.prompt("New title", task.title);
    if (newTitle) run(() => api.updateTask(task.id, { title: newTitle }));
  };

  if (loading) return <p>Loading tasks...</p>;

  return (
    <>
      <h2>My tasks</h2>
      {error && <p className="error">{error}</p>}

      <form onSubmit={add} className="box">
        <input placeholder="New task title" value={title} onChange={(e) => setTitle(e.target.value)} required />
        <div>
          {tags.map((t) => (
            <label key={t.id} className="tag">
              <input type="checkbox" checked={tagIds.includes(t.id)} onChange={() => toggleTag(t.id)} /> {t.name}
            </label>
          ))}
        </div>
        <button>Add task</button>
      </form>

      {tasks.length === 0 && <p>No tasks yet.</p>}
      {tasks.map((task) => (
        <div key={task.id} className="box">
          <b>{task.title}</b>{" "}
          <select value={task.status} onChange={(e) => run(() => api.updateTask(task.id, { status: e.target.value }))}>
            {STATUSES.map((s) => <option key={s} value={s}>{s.replace("_", " ")}</option>)}
          </select>
          <div>Tags: {task.tags.map((t) => t.name).join(", ") || "none"}</div>
          <button onClick={() => rename(task)}>Rename</button>{" "}
          <button onClick={() => window.confirm("Delete this task?") && run(() => api.deleteTask(task.id))}>Delete</button>
        </div>
      ))}
    </>
  );
}
