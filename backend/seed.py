from datetime import date, timedelta
from db import SCHEMA, transaction
import logic

MEMBERS = [("Asha Rao", 1, 2, ["plumbing"]), ("Ravi Kumar", 1, 3, ["electrical", "ac repair"]),
           ("Meena Iyer", 1, 2, ["electrical"]), ("Imran Ali", 0, 3, ["carpentry"])]
# customer, skill, priority, days until deadline
REQUESTS = [("Lakshmi Stores", "plumbing", 3, 1), ("Green Park Flats", "electrical", 2, 3),
            ("Sai Clinic", "ac repair", 3, -2), ("Hotel Annapurna", "electrical", 1, 5),
            ("Priya Sharma", "carpentry", 2, 4), ("City School", "painting", 1, 7),
            ("Venkat Reddy", "plumbing", 2, 2), ("Star Bakery", "plumbing", 1, -1)]

def run():
    with transaction() as con:
        for statement in SCHEMA.split(";"):
            if statement.strip(): con.execute(statement)
        if con.execute("SELECT 1 FROM members").fetchone(): return
        def skill(name):
            con.execute("INSERT OR IGNORE INTO skills(name) VALUES(?)", (name,))
            return con.execute("SELECT id FROM skills WHERE name=?", (name,)).fetchone()[0]
        for name, available, limit, skills in MEMBERS:
            mid = con.execute("INSERT INTO members(name,available,max_tasks) VALUES(?,?,?)", (name, available, limit)).lastrowid
            for s in skills: con.execute("INSERT INTO member_skills VALUES(?,?)", (mid, skill(s)))
        for customer, s, priority, days in REQUESTS:
            con.execute("INSERT INTO requests(customer,skill_id,priority,deadline) VALUES(?,?,?,?)",
                        (customer, skill(s), priority, (date.today() + timedelta(days)).isoformat()))
        logic.assign_pending(con)
