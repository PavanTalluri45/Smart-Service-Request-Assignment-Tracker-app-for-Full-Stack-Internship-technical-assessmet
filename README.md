# Smart Service Request & Assignment Tracker

A web app to manage team members and service requests, and to assign work automatically.

**Stack:** Next.js (frontend), FastAPI (backend), SQLite (database)

## Features
- Manage members: name, skills, availability and maximum active tasks
- Manage requests: customer, skill, priority, status and deadline
- Automatic assignment by skill, priority and workload
- Dashboard: pending requests, overdue tasks and workload per member
- Manual reassignment with rule checks

## Run (Windows)
Needs Python 3.10+ and Node 20+. Start both terminals in the main project folder.

**Terminal 1: backend**
```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --port 8000
```

**Terminal 2: frontend**
```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:3000. Sample data loads on first start.
To reset the data, stop the backend and delete `backend/tracker.db`.

**Tests** (in `backend`, with `.venv` active): `python -m pytest`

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
```text
UI (app/page.jsx) -> API (main.py) -> Rules (logic.py) -> Database (SQLite)
```

`db.py` handles the database connection and transactions.

## Folder structure
```text
backend/
  main.py            API endpoints and input checks
  logic.py           assignment rules
  db.py              tables and transactions
  seed.py            sample data
  requirements.txt
  tests/test_rules.py
frontend/
  app/page.jsx       screen
  app/layout.jsx
  app/globals.css
  next.config.mjs    sends /api calls to the backend
  package.json
```

## Database
| Table | Key fields | Relation |
|---|---|---|
| members | id, name, available, max_tasks, last_assigned_at | has many requests |
| skills | id, name (unique) | used by members and requests |
| member_skills | member_id, skill_id | links members and skills (many-to-many) |
| requests | id, customer, skill_id, priority, deadline, status, member_id, note | one skill, zero or one member |
| assignment_history | id, request_id, member_id, reason, created_at | one row per assignment |

Workload is counted from `requests`, so it is not stored twice.

## API
| Endpoint | Input | Output |
|---|---|---|
| GET /api/dashboard | none | members (with load, skills), requests (with overdue) |
| POST /api/members | name, skills[], available, max_tasks | 201 {id} |
| PUT /api/members/{id} | same as above | {id} |
| POST /api/requests | customer, skill, priority (1 low, 2 medium, 3 high), deadline (YYYY-MM-DD) | 201 {id} |
| PATCH /api/requests/{id}/status | status: pending, in_progress, done | {ok} |
| POST /api/requests/{id}/reassign | member_id | {ok} |

Errors: 404 not found, 409 rule broken, 422 bad input.
Interactive API docs: http://127.0.0.1:8000/docs

## Assumptions and limitations
- One skill per request. A small team, one office, one time zone.
- No login, no delete, no editing of a request after it is created.
- Overdue requests are marked, but priority does not rise automatically.
- A skill typed with a spelling mistake becomes a new skill.
- SQLite allows one writer at a time. Use PostgreSQL for more users.
- Two requests arriving at the same moment were not tested.

## AI Prompting and Development Workflow
AI Tool Used: Claude

### 1. My Development Approach
I used Claude as a coding assistant throughout the development process to understand the requirements, plan the implementation, troubleshoot errors, and validate functionality. I handled the local project setup, dependency installation, application execution, and testing.

### 2. Key Prompts and AI Assistance
* **Requirement Analysis:** I shared the assessment PDF and HR email with Claude to identify the assignment requirements, constraints, and suitable technology stack.
* **Implementation Planning:** I used Claude to generate an initial implementation, including application code, automated tests, and documentation.
* **Project Setup:** I decided to set up the project manually instead of using a pre-generated ZIP file. I requested the required packages, installation steps, and code, then configured the project locally.
* **Dependency Management:** I reviewed the npm installation output, identified warnings, and consulted Claude to resolve them.
* **Debugging:** I shared browser screenshots and console errors with Claude to investigate unexpected behaviour and verify the application.

### 3. AI Mistake and My Correction
Claude initially recommended Next.js version `15.5.9`, which triggered security warnings during installation.
While reviewing the npm output, I noticed these warnings and discussed them with Claude. I updated Next.js to version `15.5.31` and continued testing the application.

### 4. Testing and Validation
I personally performed both automated and manual testing to verify that the application met the assignment requirements.

* **Automated Testing:** Executed all four automated tests successfully.
* **Manual Testing:** Performed seven browser-based tests covering task assignment, task completion, skill mismatch, manual reassignment, employee availability changes, and past-date validation.

### 5. Additional Debugging
During browser testing, I encountered a hydration warning. After investigating the console output with Claude's assistance, I identified that a browser extension was modifying the page and causing the warning.

### 6. My Contribution
My responsibilities throughout the development process included:

* Understanding the assessment requirements.
* Setting up and configuring the project locally.
* Installing and managing dependencies.
* Reviewing installation warnings and applying corrections.
* Running and testing the application.
* Identifying issues and investigating their causes.
* Validating application functionality against the assignment requirements.

Claude assisted with code generation, technical guidance, and troubleshooting, while I actively handled the setup, execution, debugging, and validation of the application.