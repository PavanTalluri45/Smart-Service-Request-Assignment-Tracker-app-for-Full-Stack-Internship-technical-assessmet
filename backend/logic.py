"""All business rules live here."""
from datetime import datetime

LOAD = "(SELECT COUNT(*) FROM requests r WHERE r.member_id=m.id AND r.status IN ('assigned','in_progress'))"

def has_skill(con, member_id, skill_id):
    return con.execute("SELECT 1 FROM member_skills WHERE member_id=? AND skill_id=?",
                       (member_id, skill_id)).fetchone() is not None

def block_reason(con, member_id, skill_id):
    """Why this member cannot take a task. None means they can."""
    m = con.execute(f"SELECT m.*, {LOAD} AS load FROM members m WHERE id=?", (member_id,)).fetchone()
    if not m: return "Member not found"
    if not has_skill(con, member_id, skill_id): return "Member does not have the required skill"
    if not m["available"]: return "Member is unavailable"
    if m["load"] >= m["max_tasks"]: return "Member is at maximum tasks"
    return None

def give(con, request_id, member_id, reason):
    now = datetime.now().isoformat()
    con.execute("UPDATE requests SET member_id=?, status='assigned', note=NULL WHERE id=?", (member_id, request_id))
    con.execute("UPDATE members SET last_assigned_at=? WHERE id=?", (now, member_id))
    con.execute("INSERT INTO assignment_history(request_id,member_id,reason) VALUES(?,?,?)",
                (request_id, member_id, reason))

def assign_pending(con):
    """High priority first, then nearest deadline. Pick the least loaded member."""
    pending = con.execute("SELECT * FROM requests WHERE status='pending' ORDER BY priority DESC, deadline, id").fetchall()
    for r in pending:
        best = con.execute(f"""
            SELECT m.id FROM members m JOIN member_skills s ON s.member_id=m.id
            WHERE s.skill_id=? AND m.available=1 AND {LOAD} < m.max_tasks
            ORDER BY {LOAD}*1.0/m.max_tasks, m.last_assigned_at, m.id LIMIT 1""", (r["skill_id"],)).fetchone()
        if best:
            give(con, r["id"], best["id"], "auto")
            continue
        skilled = con.execute("SELECT m.available FROM members m JOIN member_skills s ON s.member_id=m.id WHERE s.skill_id=?",
                              (r["skill_id"],)).fetchall()
        note = ("No member has this skill" if not skilled else
                "All skilled members are unavailable" if not any(m["available"] for m in skilled) else
                "All available skilled members are full")
        con.execute("UPDATE requests SET note=? WHERE id=?", (note, r["id"]))

def release_invalid(con, member_id):
    """Return open tasks to the queue if the member can no longer do them."""
    con.execute("""UPDATE requests SET status='pending', member_id=NULL
        WHERE member_id=? AND status IN ('assigned','in_progress') AND (
          (SELECT available FROM members WHERE id=?)=0 OR
          skill_id NOT IN (SELECT skill_id FROM member_skills WHERE member_id=?))""",
        (member_id, member_id, member_id))
