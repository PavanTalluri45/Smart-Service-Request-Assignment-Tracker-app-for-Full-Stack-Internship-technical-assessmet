import os, sys, tempfile
os.environ["DB_PATH"] = os.path.join(tempfile.mkdtemp(), "t.db")
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from fastapi.testclient import TestClient
from main import app
api = TestClient(app)
data = lambda: api.get("/api/dashboard").json()

def test_nobody_over_limit():
    assert all(m["load"] <= m["max_tasks"] for m in data()["members"])

def test_no_skill_stays_pending():
    r = next(r for r in data()["requests"] if r["skill"] == "painting")
    assert r["status"] == "pending" and r["note"] == "No member has this skill"

def test_bad_input_and_bad_reassign():
    body = {"customer": " ", "skill": "plumbing", "priority": 9, "deadline": "2000-01-01"}
    assert api.post("/api/requests", json=body).status_code == 422
    r = next(r for r in data()["requests"] if r["skill"] == "painting")
    assert api.post(f"/api/requests/{r['id']}/reassign", json={"member_id": 1}).status_code == 409

def test_unavailable_member_releases_tasks():
    m = next(m for m in data()["members"] if m["name"] == "Asha Rao")
    api.put(f"/api/members/{m['id']}", json={**m, "available": False})
    assert not [r for r in data()["requests"] if r["member_id"] == m["id"]]
