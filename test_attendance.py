"""
Attendance feature test cases — daily + monthly.

Run:  PYTHONPATH=.deps python3 test_attendance.py
Uses a temporary SQLite DB (DB_PATH env) so the real /app/data/madrasa.db is untouched.
"""
import os
import sys
import tempfile
import hashlib

# ---- Test DB setup (MUST be set before importing app) ----
_TMP = tempfile.mkdtemp(prefix="madrasa_test_")
os.environ["DB_PATH"] = os.path.join(_TMP, "test.db")
os.environ["SECRET_KEY"] = "test-secret-key"
os.environ["MASTER_USERNAME"] = "master"
os.environ["MASTER_PASSWORD"] = "master123"
os.environ["COOKIE_SECURE"] = "0"

from fastapi.testclient import TestClient  # noqa: E402
from app.main import app, make_session  # noqa: E402
from app.db import db  # noqa: E402

client = TestClient(app)

PASS = 0
FAIL = 0
FAILURES = []


def auth_cookie(mid=1):
    return {"session": make_session("madrasa", mid)}


def clear_attendance():
    with db() as conn:
        conn.execute("DELETE FROM attendance")


def seed_students():
    """Ensure test students exist for madrasa 1 (and a second madrasa for tenant tests)."""
    with db() as conn:
        # ensure madrasa 2 exists and is approved (AuthMiddleware requires approved)
        row = conn.execute("SELECT id FROM madrasas WHERE id=2").fetchone()
        if not row:
            conn.execute(
                "INSERT INTO madrasas (id, name, username, password_hash, status) VALUES (2, 'Test Madrasa 2', 'test2', ?, 'approved')",
                (hashlib.sha256("test123".encode()).hexdigest(),),
            )
        else:
            conn.execute("UPDATE madrasas SET status='approved' WHERE id=2")
        # madrasa 1 students
        conn.execute("DELETE FROM students WHERE madrasa_id=1")
        conn.execute(
            "INSERT INTO students (id, madrasa_id, name, class_name, status) VALUES (1,1,'Asiya Fathima','1st','active')"
        )
        conn.execute(
            "INSERT INTO students (id, madrasa_id, name, class_name, status) VALUES (2,1,'Mohammed Awais','1st','active')"
        )
        conn.execute(
            "INSERT INTO students (id, madrasa_id, name, class_name, status) VALUES (3,1,'Zainab','2nd','active')"
        )
        # madrasa 2 student with UNIQUE id=100 (students.id is global PRIMARY KEY)
        conn.execute("DELETE FROM students WHERE madrasa_id=2")
        conn.execute(
            "INSERT INTO students (id, madrasa_id, name, class_name, status) VALUES (100,2,'Other Madrasa Kid','1st','active')"
        )


def mark(date, payload, mid=1):
    """POST /api/attendance/mark with a payload list."""
    import json
    fd = {"date": date, "payload": json.dumps(payload)}
    return client.post("/api/attendance/mark", data=fd, cookies=auth_cookie(mid))


def get_attendance(date="", class_name="", mid=1):
    q = f"/api/attendance?date={date}&class_name={class_name}"
    return client.get(q, cookies=auth_cookie(mid))


def get_monthly(month="", class_name="", mid=1):
    q = f"/api/attendance/monthly?month={month}&class_name={class_name}"
    return client.get(q, cookies=auth_cookie(mid))


def get_summary(date="", mid=1):
    q = f"/api/attendance/summary?date={date}"
    return client.get(q, cookies=auth_cookie(mid))


def check(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"  [PASS] {name}")
    else:
        FAIL += 1
        FAILURES.append((name, detail))
        print(f"  [FAIL] {name}  {detail}")


# ================= DAILY TESTS =================

def test_daily_mark_and_get():
    print("\n[Daily] mark + get statuses")
    clear_attendance()
    seed_students()
    r = mark("2026-12-01", [{"student_id": 1, "status": "present"},
                            {"student_id": 2, "status": "absent"},
                            {"student_id": 3, "status": "late"}])
    check("mark returns ok", r.status_code == 200 and r.json().get("ok") is True, str(r.json()))
    check("mark count = 3", r.json().get("count") == 3, str(r.json()))

    d = get_attendance(date="2026-12-01").json()
    by_id = {s["id"]: s["status"] for s in d["students"]}
    check("student1 present", by_id.get(1) == "present", str(by_id))
    check("student2 absent", by_id.get(2) == "absent", str(by_id))
    check("student3 late", by_id.get(3) == "late", str(by_id))


def test_daily_upsert_no_duplicate():
    print("\n[Daily] upsert — same date re-mark, no duplicate")
    clear_attendance()
    seed_students()
    mark("2026-12-02", [{"student_id": 1, "status": "present"}])
    # re-mark same student same date with different status
    r = mark("2026-12-02", [{"student_id": 1, "status": "absent"}])
    check("re-mark ok", r.status_code == 200, str(r.json()))
    with db() as conn:
        n = conn.execute("SELECT COUNT(*) c FROM attendance WHERE student_id=1 AND date='2026-12-02'").fetchone()["c"]
    check("no duplicate rows", n == 1, f"rows={n}")
    d = get_attendance(date="2026-12-02").json()
    by_id = {s["id"]: s["status"] for s in d["students"]}
    check("status updated to absent", by_id.get(1) == "absent", str(by_id))


def test_daily_class_filter():
    print("\n[Daily] class filter")
    clear_attendance()
    seed_students()
    mark("2026-12-03", [{"student_id": 1, "status": "present"},
                        {"student_id": 2, "status": "present"},
                        {"student_id": 3, "status": "absent"}])
    d = get_attendance(date="2026-12-03", class_name="1st").json()
    ids = [s["id"] for s in d["students"]]
    check("only 1st class students", set(ids) == {1, 2}, f"ids={ids}")
    d2 = get_attendance(date="2026-12-03", class_name="2nd").json()
    ids2 = [s["id"] for s in d2["students"]]
    check("only 2nd class students", set(ids2) == {3}, f"ids={ids2}")


def test_daily_unmarked_ignored():
    print("\n[Daily] unmarked students ignored on save")
    clear_attendance()
    seed_students()
    # only student 1 marked; student 2,3 unmarked (not in payload)
    r = mark("2026-12-04", [{"student_id": 1, "status": "present"}])
    check("mark count = 1", r.json().get("count") == 1, str(r.json()))
    with db() as conn:
        n = conn.execute("SELECT COUNT(*) c FROM attendance WHERE date='2026-12-04'").fetchone()["c"]
    check("only 1 row saved", n == 1, f"rows={n}")


def test_daily_invalid_status_rejected():
    print("\n[Daily] invalid status rejected")
    clear_attendance()
    seed_students()
    r = mark("2026-12-05", [{"student_id": 1, "status": "holiday"}])
    check("invalid status not saved", r.json().get("count") == 0, str(r.json()))
    with db() as conn:
        n = conn.execute("SELECT COUNT(*) c FROM attendance WHERE date='2026-12-05'").fetchone()["c"]
    check("no rows for invalid status", n == 0, f"rows={n}")


def test_daily_other_madrasa_not_saved():
    print("\n[Daily] other madrasa student not saved (tenant isolation)")
    clear_attendance()
    seed_students()
    # madrasa 1 tries to save student_id=100 (which belongs to madrasa 2)
    r = mark("2026-12-07", [{"student_id": 100, "status": "present"}], mid=1)
    check("mark ok", r.status_code == 200, str(r.json()))
    check("count = 0 (not saved)", r.json().get("count") == 0, str(r.json()))
    with db() as conn:
        row = conn.execute(
            "SELECT madrasa_id FROM attendance WHERE student_id=100 AND date='2026-12-07'"
        ).fetchone()
    check("other madrasa student NOT saved", row is None, f"row={dict(row) if row else None}")


def test_daily_invalid_date_rejected():
    print("\n[Daily] invalid date format rejected (BUG: currently no validation)")
    clear_attendance()
    seed_students()
    r = mark("not-a-date", [{"student_id": 1, "status": "present"}])
    with db() as conn:
        n = conn.execute("SELECT COUNT(*) c FROM attendance WHERE date='not-a-date'").fetchone()["c"]
    # Expected: invalid date should NOT be saved. Currently it IS saved -> this will FAIL.
    check("invalid date not saved", n == 0, f"rows={n} (bug: no date validation)")


# ================= MONTHLY TESTS =================

def test_monthly_counts():
    print("\n[Monthly] per-student present/absent/late counts")
    clear_attendance()
    seed_students()
    # student 1: present on 3 days, absent 1 day
    mark("2026-12-01", [{"student_id": 1, "status": "present"}])
    mark("2026-12-02", [{"student_id": 1, "status": "present"}])
    mark("2026-12-03", [{"student_id": 1, "status": "present"}])
    mark("2026-12-04", [{"student_id": 1, "status": "absent"}])
    # student 2: late 2 days
    mark("2026-12-01", [{"student_id": 2, "status": "late"}])
    mark("2026-12-02", [{"student_id": 2, "status": "late"}])
    # student 3: absent 1 day
    mark("2026-12-01", [{"student_id": 3, "status": "absent"}])

    d = get_monthly(month="2026-12").json()
    by_id = {s["id"]: s for s in d["students"]}
    s1 = by_id.get(1)
    check("student1 present=3", s1 and s1["present"] == 3, str(s1))
    check("student1 absent=1", s1 and s1["absent"] == 1, str(s1))
    s2 = by_id.get(2)
    check("student2 late=2", s2 and s2["late"] == 2, str(s2))
    s3 = by_id.get(3)
    check("student3 absent=1", s3 and s3["absent"] == 1, str(s3))


def test_monthly_class_filter():
    print("\n[Monthly] class filter")
    clear_attendance()
    seed_students()
    mark("2026-12-01", [{"student_id": 1, "status": "present"},
                        {"student_id": 3, "status": "absent"}])
    d = get_monthly(month="2026-12", class_name="1st").json()
    ids = [s["id"] for s in d["students"]]
    check("monthly 1st class only", set(ids) == {1, 2}, f"ids={ids}")
    d2 = get_monthly(month="2026-12", class_name="2nd").json()
    ids2 = [s["id"] for s in d2["students"]]
    check("monthly 2nd class only", set(ids2) == {3}, f"ids={ids2}")


def test_monthly_empty_month():
    print("\n[Monthly] empty month returns all data")
    clear_attendance()
    seed_students()
    mark("2026-12-01", [{"student_id": 1, "status": "present"}])
    mark("2026-11-16", [{"student_id": 2, "status": "absent"}])
    d = get_monthly(month="").json()
    by_id = {s["id"]: s for s in d["students"]}
    check("student1 present=1 (all months)", by_id.get(1, {}).get("present") == 1, str(by_id.get(1)))
    check("student2 absent=1 (all months)", by_id.get(2, {}).get("absent") == 1, str(by_id.get(2)))


# ================= SUMMARY TESTS =================

def test_summary_by_date():
    print("\n[Summary] by date")
    clear_attendance()
    seed_students()
    mark("2026-12-10", [{"student_id": 1, "status": "present"},
                        {"student_id": 2, "status": "absent"},
                        {"student_id": 3, "status": "late"}])
    s = get_summary(date="2026-12-10").json()
    check("present=1", s.get("present") == 1, str(s))
    check("absent=1", s.get("absent") == 1, str(s))
    check("late=1", s.get("late") == 1, str(s))


def test_summary_all():
    print("\n[Summary] empty date = all data")
    clear_attendance()
    seed_students()
    mark("2026-12-10", [{"student_id": 1, "status": "present"}])
    mark("2026-12-11", [{"student_id": 2, "status": "absent"}])
    s = get_summary(date="").json()
    check("present=1 total", s.get("present") == 1, str(s))
    check("absent=1 total", s.get("absent") == 1, str(s))


# ================= MULTI-TENANT CONFLICT TEST =================

def test_multi_tenant_conflict_isolation():
    print("\n[Multi-tenant] madrasa 1 and madrasa 2 save their OWN students on same date — no cross-contamination")
    clear_attendance()
    seed_students()
    # madrasa 1 marks its student id=1 present on 2026-12-21
    mark("2026-12-21", [{"student_id": 1, "status": "present"}], mid=1)
    # madrasa 2 marks its OWN student id=100 absent on same date
    mark("2026-12-21", [{"student_id": 100, "status": "absent"}], mid=2)
    with db() as conn:
        r1 = conn.execute(
            "SELECT status FROM attendance WHERE student_id=1 AND date='2026-12-21'"
        ).fetchone()
        r2 = conn.execute(
            "SELECT status FROM attendance WHERE student_id=100 AND date='2026-12-21'"
        ).fetchone()
        n = conn.execute(
            "SELECT COUNT(*) c FROM attendance WHERE date='2026-12-21'"
        ).fetchone()["c"]
    check("madrasa1 student saved present", r1 is not None and r1["status"] == "present", f"row={dict(r1) if r1 else None}")
    check("madrasa2 student saved absent", r2 is not None and r2["status"] == "absent", f"row={dict(r2) if r2 else None}")
    check("exactly 2 rows total (no collision)", n == 2, f"rows={n}")


# ================= SUNDAY HOLIDAY TESTS =================

def test_sunday_holiday_mark_rejected():
    print("\n[Sunday] marking on Sunday rejected (holiday)")
    clear_attendance()
    seed_students()
    r = mark("2026-11-29", [{"student_id": 1, "status": "present"}])
    check("mark rejected with holiday error", r.json().get("error") == "holiday", str(r.json()))
    check("count = 0", r.json().get("count") == 0, str(r.json()))
    with db() as conn:
        n = conn.execute("SELECT COUNT(*) c FROM attendance WHERE date='2026-11-29'").fetchone()["c"]
    check("no rows saved on Sunday", n == 0, f"rows={n}")


def test_sunday_holiday_get():
    print("\n[Sunday] GET on Sunday returns holiday flag + status")
    clear_attendance()
    seed_students()
    d = get_attendance(date="2026-11-29").json()
    check("holiday flag true", d.get("holiday") is True, str(d))
    check("all students holiday status", all(s["status"] == "holiday" for s in d["students"]), str(d["students"]))


def test_sunday_holiday_monthly_excluded():
    print("\n[Sunday] monthly report excludes Sundays")
    clear_attendance()
    seed_students()
    # mark Sat 2026-11-28 present via API
    mark("2026-11-28", [{"student_id": 1, "status": "present"}])
    # insert a Sunday row directly (bypass API since mark rejects Sundays)
    with db() as conn:
        conn.execute("INSERT INTO attendance (madrasa_id, student_id, date, status) VALUES (1,1,'2026-11-29','present')")
    m = get_monthly(month="2026-11").json()
    by_id = {s["id"]: s for s in m["students"]}
    check("student1 present=1 (Sunday excluded)", by_id.get(1, {}).get("present") == 1, str(by_id.get(1)))


# ================= RUNNER =================

def main():
    print("=" * 60)
    print("MADRASA ATTENDANCE TEST SUITE (daily + monthly)")
    print("=" * 60)
    tests = [
        test_daily_mark_and_get,
        test_daily_upsert_no_duplicate,
        test_daily_class_filter,
        test_daily_unmarked_ignored,
        test_daily_invalid_status_rejected,
        test_daily_other_madrasa_not_saved,
        test_daily_invalid_date_rejected,
        test_monthly_counts,
        test_monthly_class_filter,
        test_monthly_empty_month,
        test_summary_by_date,
        test_summary_all,
        test_multi_tenant_conflict_isolation,
        test_sunday_holiday_mark_rejected,
        test_sunday_holiday_get,
        test_sunday_holiday_monthly_excluded,
    ]
    for t in tests:
        try:
            t()
        except Exception as e:
            global FAIL
            FAIL += 1
            FAILURES.append((t.__name__, f"EXCEPTION: {e}"))
            print(f"  [ERROR] {t.__name__}: {e}")

    print("\n" + "=" * 60)
    print(f"RESULT: {PASS} passed, {FAIL} failed")
    if FAILURES:
        print("\nFailed tests:")
        for name, detail in FAILURES:
            print(f"  - {name}: {detail}")
    print("=" * 60)
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
