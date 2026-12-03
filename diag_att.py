"""Diagnostic: reproduce Afrose's attendance bug (save not persisting / stale display)."""
import os, sys, tempfile, json, hashlib

_TMP = tempfile.mkdtemp(prefix="madrasa_diag_")
os.environ["DB_PATH"] = os.path.join(_TMP, "test.db")
os.environ["SECRET_KEY"] = "test-secret-key"
os.environ["MASTER_USERNAME"] = "master"
os.environ["MASTER_PASSWORD"] = "master123"
os.environ["COOKIE_SECURE"] = "0"

from fastapi.testclient import TestClient
from app.main import app, make_session
from app.db import db

client = TestClient(app)
cookie = {"session": make_session("madrasa", 1)}

def seed():
    with db() as conn:
        conn.execute("DELETE FROM attendance")
        conn.execute("DELETE FROM students WHERE madrasa_id=1")
        conn.execute("INSERT INTO students (id, madrasa_id, name, class_name, status) VALUES (1,1,'Asiya Fathima','1st','active')")
        conn.execute("INSERT INTO students (id, madrasa_id, name, class_name, status) VALUES (4,1,'Mohammed Awais','1st','active')")

def mark(date, payload):
    fd = {"date": date, "payload": json.dumps(payload)}
    return client.post("/api/attendance/mark", data=fd, cookies=cookie)

def get(date):
    return client.get(f"/api/attendance?date={date}", cookies=cookie).json()

def monthly(month):
    return client.get(f"/api/attendance/monthly?month={month}", cookies=cookie).json()

seed()

# Step 1: existing data — 28 Nov: student1 present, student4 absent
print("== Mark 28 Nov: s1 present, s4 absent ==")
r = mark("2026-11-28", [{"student_id":1,"status":"present"},{"student_id":4,"status":"absent"}])
print("mark resp:", r.json())

print("\n== GET 28 Nov (expect 1 present 1 absent) ==")
d = get("2026-11-28")
print([(s["id"], s["status"]) for s in d["students"]])

# Step 2: mark BOTH present on 28 Nov
print("\n== Mark 28 Nov: BOTH present ==")
r = mark("2026-11-28", [{"student_id":1,"status":"present"},{"student_id":4,"status":"present"}])
print("mark resp:", r.json())

print("\n== GET 28 Nov (expect 2 present) ==")
d = get("2026-11-28")
print([(s["id"], s["status"]) for s in d["students"]])

# Step 3: mark all days present for Nov, then monthly
print("\n== Mark all Nov days present for both students ==")
for day in range(1, 31):
    date = f"2026-11-{day:02d}"
    mark(date, [{"student_id":1,"status":"present"},{"student_id":4,"status":"present"}])

print("\n== Monthly Nov (expect present=30 each, absent=0) ==")
m = monthly("2026-11")
for s in m["students"]:
    print(f"  {s['name']}: present={s['present']} absent={s['absent']} late={s['late']}")

print("\n== DB raw check ==")
with db() as conn:
    rows = conn.execute("SELECT student_id, date, status FROM attendance WHERE date LIKE '2026-11%' ORDER BY date, student_id").fetchall()
    print("total rows:", len(rows))
    for r in rows[:6]:
        print(" ", dict(r))
