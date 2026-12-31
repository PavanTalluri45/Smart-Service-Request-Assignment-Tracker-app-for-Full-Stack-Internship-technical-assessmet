import os, sqlite3
from contextlib import contextmanager

SCHEMA = """
CREATE TABLE IF NOT EXISTS members(id INTEGER PRIMARY KEY, name TEXT NOT NULL,
  available INTEGER NOT NULL DEFAULT 1, max_tasks INTEGER NOT NULL CHECK(max_tasks>0), last_assigned_at TEXT);
CREATE TABLE IF NOT EXISTS skills(id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE);
CREATE TABLE IF NOT EXISTS member_skills(member_id INTEGER REFERENCES members(id), skill_id INTEGER REFERENCES skills(id),
  PRIMARY KEY(member_id, skill_id));
CREATE TABLE IF NOT EXISTS requests(id INTEGER PRIMARY KEY, customer TEXT NOT NULL,
  skill_id INTEGER NOT NULL REFERENCES skills(id), priority INTEGER NOT NULL CHECK(priority IN (1,2,3)),
  deadline TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending'
  CHECK(status IN ('pending','assigned','in_progress','done')),
  member_id INTEGER REFERENCES members(id), note TEXT);
CREATE TABLE IF NOT EXISTS assignment_history(id INTEGER PRIMARY KEY, request_id INTEGER REFERENCES requests(id),
  member_id INTEGER REFERENCES members(id), reason TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
"""

@contextmanager
def transaction():
    con = sqlite3.connect(os.getenv("DB_PATH", "tracker.db"), timeout=10, isolation_level=None)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys=ON")
    try:
        con.execute("BEGIN IMMEDIATE")  # one writer at a time: no double booking
        yield con
        con.execute("COMMIT")
    except Exception:
        con.execute("ROLLBACK")
        raise
    finally:
        con.close()
