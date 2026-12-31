from datetime import date
from typing import Literal
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, StringConstraints
from typing_extensions import Annotated
from db import SCHEMA, transaction
import logic
import seed

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]

class MemberIn(BaseModel):
    name: Name
    skills: list[Name] = Field(min_length=1)
    available: bool = True
    max_tasks: int = Field(3, ge=1, le=20)

class RequestIn(BaseModel):
    customer: Name
    skill: Name
    priority: int = Field(ge=1, le=3)
    deadline: date

class Status(BaseModel):
    status: Literal["pending", "in_progress", "done"]

class Reassign(BaseModel):
    member_id: int

app = FastAPI(title="Service Request Tracker")
seed.run()

def skill_id(con, name):
    name = name.lower()
    con.execute("INSERT OR IGNORE INTO skills(name) VALUES(?)", (name,))
    return con.execute("SELECT id FROM skills WHERE name=?", (name,)).fetchone()["id"]

def find(con, table, id):
    row = con.execute(f"SELECT * FROM {table} WHERE id=?", (id,)).fetchone()
    if not row: raise HTTPException(404, "Not found")
    return row

@app.get("/api/dashboard")
def dashboard():
    with transaction() as con:
        members = [dict(m) for m in con.execute(f"SELECT m.*, {logic.LOAD} AS load FROM members m ORDER BY name")]
        for m in members:
            m["skills"] = [s[0] for s in con.execute("SELECT name FROM skills JOIN member_skills ON id=skill_id WHERE member_id=?", (m["id"],))]
        requests = [dict(r) for r in con.execute("""SELECT r.*, s.name AS skill, m.name AS member FROM requests r
            JOIN skills s ON s.id=r.skill_id LEFT JOIN members m ON m.id=r.member_id
            ORDER BY r.status='done', r.priority DESC, r.deadline""")]
    today = date.today().isoformat()
    for r in requests:
        r["overdue"] = r["status"] != "done" and r["deadline"] < today
    return {"members": members, "requests": requests}

def save_member(data: MemberIn, member_id=None):
    with transaction() as con:
        values = (data.name, data.available, data.max_tasks)
        if member_id is None:
            member_id = con.execute("INSERT INTO members(name,available,max_tasks) VALUES(?,?,?)", values).lastrowid
        else:
            find(con, "members", member_id)
            con.execute("UPDATE members SET name=?,available=?,max_tasks=? WHERE id=?", (*values, member_id))
        con.execute("DELETE FROM member_skills WHERE member_id=?", (member_id,))
        for s in data.skills:
            con.execute("INSERT OR IGNORE INTO member_skills VALUES(?,?)", (member_id, skill_id(con, s)))
        logic.release_invalid(con, member_id)
        logic.assign_pending(con)
    return {"id": member_id}

@app.post("/api/members", status_code=201)
def add_member(data: MemberIn): return save_member(data)

@app.put("/api/members/{id}")
def edit_member(id: int, data: MemberIn): return save_member(data, id)

@app.post("/api/requests", status_code=201)
def add_request(data: RequestIn):
    if data.deadline < date.today(): raise HTTPException(422, "Deadline cannot be in the past")
    with transaction() as con:
        rid = con.execute("INSERT INTO requests(customer,skill_id,priority,deadline) VALUES(?,?,?,?)",
            (data.customer, skill_id(con, data.skill), data.priority, data.deadline.isoformat())).lastrowid
        logic.assign_pending(con)
    return {"id": rid}

@app.patch("/api/requests/{id}/status")
def set_status(id: int, data: Status):
    with transaction() as con:
        r = find(con, "requests", id)
        if r["status"] == "done": raise HTTPException(409, "Done requests cannot change")
        if data.status != "pending" and not r["member_id"]: raise HTTPException(409, "Assign a member first")
        member = None if data.status == "pending" else r["member_id"]
        con.execute("UPDATE requests SET status=?, member_id=? WHERE id=?", (data.status, member, id))
        logic.assign_pending(con)
    return {"ok": True}

@app.post("/api/requests/{id}/reassign")
def reassign(id: int, data: Reassign):
    with transaction() as con:
        r = find(con, "requests", id)
        if r["status"] == "done": raise HTTPException(409, "Done requests cannot change")
        if r["member_id"] == data.member_id: raise HTTPException(409, "Already assigned to this member")
        problem = logic.block_reason(con, data.member_id, r["skill_id"])
        if problem: raise HTTPException(409, problem)
        logic.give(con, id, data.member_id, "manual")
        logic.assign_pending(con)
    return {"ok": True}
