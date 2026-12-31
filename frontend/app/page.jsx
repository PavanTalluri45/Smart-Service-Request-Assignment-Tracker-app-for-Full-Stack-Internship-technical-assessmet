"use client";
import { useEffect, useState } from "react";
const PRIORITY = { 1: "Low", 2: "Medium", 3: "High" };

export default function Page() {
  const [data, setData] = useState({ members: [], requests: [] });
  const [error, setError] = useState("");
  const [editing, setEditing] = useState(null);

  async function load() {
    const res = await fetch("/api/dashboard");
    if (res.ok) setData(await res.json());
    else setError("Cannot reach the server. Start the backend.");
  }
  useEffect(() => { load(); }, []);

  async function send(url, method, body) {
    const res = await fetch(url, { method, headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
    const out = await res.json().catch(() => ({}));
    setError(res.ok ? "" : typeof out.detail === "string" ? out.detail : "Check your input and try again.");
    await load();
    return res.ok;
  }

  async function addRequest(e) {
    e.preventDefault();
    const form = e.target;
    const f = Object.fromEntries(new FormData(form));
    if (await send("/api/requests", "POST", { ...f, priority: Number(f.priority) })) form.reset();
  }

  async function saveMember(e) {
    e.preventDefault();
    const form = e.target;
    const f = new FormData(form);
    const body = {
      name: f.get("name"), max_tasks: Number(f.get("max_tasks")), available: f.get("available") === "on",
      skills: f.get("skills").split(",").map((s) => s.trim()).filter(Boolean),
    };
    const ok = await send(editing ? `/api/members/${editing.id}` : "/api/members", editing ? "PUT" : "POST", body);
    if (ok) { form.reset(); setEditing(null); }
  }

  const { members, requests } = data;
  return (
    <main>
      <h1>Service requests</h1>
      {error && <p className="error" role="alert">{error}</p>}
      <p>
        <b>{requests.filter((r) => r.status === "pending").length}</b> pending,{" "}
        <b className="late">{requests.filter((r) => r.overdue).length}</b> overdue
      </p>

      <h2>Team workload</h2>
      <div className="wrap"><table><tbody>
        {members.map((m) => (
          <tr key={m.id}>
            <td>{m.name}</td><td>{m.skills.join(", ")}</td>
            <td><meter max={m.max_tasks} value={m.load} /> {m.load} of {m.max_tasks}</td>
            <td>{m.available ? "Available" : "Unavailable"}</td>
            <td><button onClick={() => setEditing(m)}>Edit</button></td>
          </tr>
        ))}
      </tbody></table></div>

      <form key={editing?.id ?? "new"} onSubmit={saveMember}>
        <input name="name" placeholder="Member name" defaultValue={editing?.name} required />
        <input name="skills" placeholder="Skills, comma separated" defaultValue={editing?.skills.join(", ")} required />
        <input name="max_tasks" type="number" min="1" max="20" defaultValue={editing?.max_tasks ?? 3} aria-label="Maximum tasks" />
        <label><input name="available" type="checkbox" defaultChecked={editing ? !!editing.available : true} /> Available</label>
        <button>{editing ? "Save member" : "Add member"}</button>
        {editing && <button type="button" onClick={() => setEditing(null)}>Cancel</button>}
      </form>

      <h2>Requests</h2>
      <form onSubmit={addRequest}>
        <input name="customer" placeholder="Customer" required />
        <input name="skill" placeholder="Required skill" required />
        <select name="priority" defaultValue="2" aria-label="Priority">
          {[1, 2, 3].map((p) => <option key={p} value={p}>{PRIORITY[p]}</option>)}
        </select>
        <input name="deadline" type="date" aria-label="Deadline" required />
        <button>Add request</button>
      </form>

      <div className="wrap"><table>
        <thead><tr><th>Customer</th><th>Skill</th><th>Priority</th><th>Deadline</th><th>Status</th><th>Assigned to</th></tr></thead>
        <tbody>
          {requests.map((r) => (
            <tr key={r.id}>
              <td>{r.customer}</td><td>{r.skill}</td><td>{PRIORITY[r.priority]}</td>
              <td className={r.overdue ? "late" : ""}>{r.deadline}{r.overdue && " (overdue)"}</td>
              <td>
                {r.status === "done" ? "Done" : (
                  <select aria-label="Status" value={r.status} onChange={(e) => send(`/api/requests/${r.id}/status`, "PATCH", { status: e.target.value })}>
                    <option value="pending">Pending</option>
                    {r.status === "assigned" && <option value="assigned">Assigned</option>}
                    <option value="in_progress">In progress</option>
                    <option value="done">Done</option>
                  </select>
                )}
                <div><small>{r.status === "pending" && r.note}</small></div>
              </td>
              <td>
                {r.status === "done" ? r.member : (
                  <select aria-label="Assigned to" value={r.member_id ?? ""} onChange={(e) => send(`/api/requests/${r.id}/reassign`, "POST", { member_id: Number(e.target.value) })}>
                    <option value="" disabled>Nobody</option>
                    {members.map((m) => <option key={m.id} value={m.id}>{m.name}</option>)}
                  </select>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table></div>
    </main>
  );
}
