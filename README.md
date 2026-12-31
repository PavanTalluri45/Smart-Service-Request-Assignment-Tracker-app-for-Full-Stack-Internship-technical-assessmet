# Smart Service Request & Assignment Tracker

FastAPI + SQLite backend, Next.js frontend.

## Run (Windows, two terminals)
Needs Python 3.10+ and Node 20+.

    cd backend
    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    uvicorn main:app --port 8000

    cd frontend
    npm install
    npm run dev

Open http://localhost:3000. Sample data loads on first start. Delete `backend/tracker.db` to reset.
Tests: `cd backend` then `pytest`.

## Business rules
1. A member can take a task only with the skill, when available, and below the limit.
2. Lowest load (active / maximum) wins. Tie: who got a task longest ago.
3. Waiting requests are served by priority, then deadline.
4. If nobody fits, the request stays pending with a reason.
5. An unavailable member, or a removed skill, returns open tasks to the queue.
6. Manual reassignment follows rule 1.
7. Setting a task to pending removes the member. It may be auto-assigned again at once.
8. Overdue = deadline before today and not done. It is calculated, not stored.
9. A higher priority request does not take away a task already given.
10. Lowering a limit keeps current tasks, but gives no new ones.

## Architecture and data flow
    UI (app/page.jsx) -> API (main.py) -> Rules (logic.py) -> DB (db.py, SQLite)

    backend/  main.py  logic.py  db.py  seed.py  tests/
    frontend/ app/page.jsx  app/layout.jsx  next.config.mjs

## Database
| Table | Key fields | Relation |
|---|---|---|
| members | id, name, available, max_tasks, last_assigned_at | |
| skills | id, name (unique) | |
| member_skills | member_id, skill_id | members many-to-many skills |
| requests | id, customer, skill_id, priority, deadline, status, member_id, note | one skill, zero or one member |
| assignment_history | id, request_id, member_id, reason, created_at | one row per assignment |

Workload is counted from `requests`, so it cannot go out of date.

## API
| Endpoint | Input | Output |
|---|---|---|
| GET /api/dashboard | none | members (with load, skills), requests (with overdue) |
| POST /api/members | name, skills[], available, max_tasks | 201 {id} |
| PUT /api/members/{id} | same as above | {id} |
| POST /api/requests | customer, skill, priority 1-3, deadline YYYY-MM-DD | 201 {id} |
| PATCH /api/requests/{id}/status | status: pending, in_progress, done | {ok} |
| POST /api/requests/{id}/reassign | member_id | {ok} |

Errors: 404 not found, 409 rule broken, 422 bad input. Interactive docs: http://127.0.0.1:8000/docs

## Assumptions and limitations
- One skill per request. A small team, one office, one time zone.
- No login, no delete, no editing of a request after it is created.
- Overdue requests are marked, but priority does not rise automatically.
- A skill typed with a spelling mistake becomes a new skill.
- SQLite allows one writer at a time. Use PostgreSQL for more users.
