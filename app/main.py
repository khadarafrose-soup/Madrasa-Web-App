import os
import hashlib
import json
import time
from datetime import datetime
from urllib.parse import urlparse

from fastapi import FastAPI, Form, Request
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.base import BaseHTTPMiddleware

from .db import db, init_db

app = FastAPI()
init_db()

SECRET = os.environ.get("SECRET_KEY", "madrasa-secret-key")
MASTER_USERNAME = os.environ.get("MASTER_USERNAME", "master")
MASTER_PASSWORD = os.environ.get("MASTER_PASSWORD", "master123")
MASTER_HASH = hashlib.sha256(MASTER_PASSWORD.encode()).hexdigest()

COOKIE_SECURE = os.environ.get("COOKIE_SECURE", "1") == "1"
LOGIN_ATTEMPTS = {}
MAX_ATTEMPTS = 10
LOCK_WINDOW = 900  # 15 min


def check_rate_limit(ip):
    now = time.time()
    attempts = [t for t in LOGIN_ATTEMPTS.get(ip, []) if now - t < LOCK_WINDOW]
    LOGIN_ATTEMPTS[ip] = attempts
    return len(attempts) >= MAX_ATTEMPTS


def record_attempt(ip):
    LOGIN_ATTEMPTS.setdefault(ip, []).append(time.time())

app.mount("/static", StaticFiles(directory="static"), name="static")


def make_session(role, madrasa_id):
    sig = hashlib.sha256(f"{role}:{madrasa_id}:{SECRET}".encode()).hexdigest()[:16]
    return f"{role}:{madrasa_id}:{sig}"


def parse_session(token):
    if not token:
        return None, 0
    parts = token.split(":")
    if len(parts) != 3:
        return None, 0
    role, mid, sig = parts
    expected = hashlib.sha256(f"{role}:{mid}:{SECRET}".encode()).hexdigest()[:16]
    if sig != expected:
        return None, 0
    return role, int(mid)


class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        path = request.url.path
        role, mid = parse_session(request.cookies.get("session", ""))
        request.state.role = role
        request.state.madrasa_id = mid
        # CSRF: same-origin check on POST
        if request.method == "POST":
            origin = request.headers.get("origin") or request.headers.get("referer")
            if origin:
                ohost = urlparse(origin).netloc
                if ohost and ohost != request.headers.get("host", ""):
                    return HTMLResponse("Invalid request origin", status_code=403)
        protected = (
            path.startswith("/api/students") or path == "/students"
            or path.startswith("/api/attendance") or path == "/attendance"
            or path.startswith("/api/fees") or path == "/fees"
            or path.startswith("/api/admin") or path == "/admin"
            or path == "/dashboard"
        )
        if protected:
            if role is None:
                return RedirectResponse("/login", status_code=303)
            if role == "madrasa":
                with db() as conn:
                    row = conn.execute("SELECT status FROM madrasas WHERE id=?", (mid,)).fetchone()
                if not row or row["status"] != "approved":
                    return RedirectResponse("/login?error=notapproved", status_code=303)
        return await call_next(request)


app.add_middleware(AuthMiddleware)


def get_madrasa_name(mid):
    with db() as conn:
        row = conn.execute("SELECT name FROM madrasas WHERE id=?", (mid,)).fetchone()
        return row["name"] if row else "Madrasa"


def render(name, mid=1, **kw):
    with open(f"static/{name}") as f:
        html = f.read()
    html = html.replace("{{MADRASA_NAME}}", get_madrasa_name(mid))
    for k, v in kw.items():
        html = html.replace("{{" + k + "}}", str(v))
    return HTMLResponse(html)


@app.get("/healthz")
def healthz():
    return {"status": "ok"}


@app.get("/sw.js")
def sw():
    return FileResponse("static/sw.js", media_type="application/javascript")


@app.get("/manifest.json")
def manifest():
    return FileResponse("static/manifest.json", media_type="application/manifest+json")


@app.get("/login", response_class=HTMLResponse)
def login_page():
    return render("login.html")


@app.post("/login")
def login(request: Request, username: str = Form(...), password: str = Form(...)):
    ip = request.client.host if request.client else "unknown"
    if check_rate_limit(ip):
        return RedirectResponse("/login?error=locked", status_code=303)
    # master admin
    if username == MASTER_USERNAME and hashlib.sha256(password.encode()).hexdigest() == MASTER_HASH:
        LOGIN_ATTEMPTS.pop(ip, None)
        resp = RedirectResponse("/admin", status_code=303)
        resp.set_cookie("session", make_session("master", 0), httponly=True, secure=COOKIE_SECURE, samesite="lax")
        return resp
    # madrasa
    with db() as conn:
        row = conn.execute("SELECT * FROM madrasas WHERE username=?", (username,)).fetchone()
    if row and hashlib.sha256(password.encode()).hexdigest() == row["password_hash"]:
        if row["status"] == "approved":
            LOGIN_ATTEMPTS.pop(ip, None)
            resp = RedirectResponse("/dashboard", status_code=303)
            resp.set_cookie("session", make_session("madrasa", row["id"]), httponly=True, secure=COOKIE_SECURE, samesite="lax")
            return resp
        elif row["status"] == "pending":
            return RedirectResponse("/login?error=pending", status_code=303)
        else:
            return RedirectResponse("/login?error=rejected", status_code=303)
    record_attempt(ip)
    return RedirectResponse("/login?error=1", status_code=303)


@app.get("/register", response_class=HTMLResponse)
def register_page():
    return render("register.html")


@app.post("/register")
def register(name: str = Form(...), username: str = Form(...), password: str = Form(...)):
    with db() as conn:
        try:
            conn.execute(
                "INSERT INTO madrasas (name, username, password_hash, status) VALUES (?,?,?,'pending')",
                (name, username, hashlib.sha256(password.encode()).hexdigest()),
            )
        except Exception:
            return RedirectResponse("/register?error=exists", status_code=303)
    return RedirectResponse("/login?registered=1", status_code=303)


@app.get("/logout")
def logout():
    resp = RedirectResponse("/login", status_code=303)
    resp.delete_cookie("session")
    return resp


@app.post("/api/change-password")
def change_password(request: Request, old_password: str = Form(...), new_password: str = Form(...)):
    if request.state.role != "madrasa":
        return {"ok": False, "error": "unauthorized"}
    mid = request.state.madrasa_id
    if len(new_password) < 8:
        return {"ok": False, "error": "weak_password"}
    with db() as conn:
        row = conn.execute("SELECT password_hash FROM madrasas WHERE id=?", (mid,)).fetchone()
        if not row or hashlib.sha256(old_password.encode()).hexdigest() != row["password_hash"]:
            return {"ok": False, "error": "old_password_wrong"}
        conn.execute("UPDATE madrasas SET password_hash=? WHERE id=?", (hashlib.sha256(new_password.encode()).hexdigest(), mid))
    return {"ok": True}


@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    if request.state.role == "madrasa":
        return RedirectResponse("/dashboard", status_code=303)
    return render("landing.html")


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request):
    return render("index.html", request.state.madrasa_id)


@app.get("/students", response_class=HTMLResponse)
def students_page(request: Request):
    return render("students.html", request.state.madrasa_id)


@app.get("/attendance", response_class=HTMLResponse)
def attendance_page(request: Request):
    return render("attendance.html", request.state.madrasa_id)


@app.get("/fees", response_class=HTMLResponse)
def fees_page(request: Request):
    return render("fees.html", request.state.madrasa_id)


# ---- Master admin ----
@app.get("/admin", response_class=HTMLResponse)
def admin_page(request: Request):
    if request.state.role != "master":
        return RedirectResponse("/login", status_code=303)
    with db() as conn:
        rows = conn.execute("SELECT * FROM madrasas ORDER BY id DESC").fetchall()
    return render("admin.html", 1, madrasas=json.dumps([dict(r) for r in rows]))


@app.post("/admin/{mid}/approve")
def admin_approve(mid: int, request: Request):
    if request.state.role != "master":
        return RedirectResponse("/login", status_code=303)
    with db() as conn:
        conn.execute("UPDATE madrasas SET status='approved' WHERE id=?", (mid,))
    return RedirectResponse("/admin", status_code=303)


@app.post("/admin/{mid}/reject")
def admin_reject(mid: int, request: Request):
    if request.state.role != "master":
        return RedirectResponse("/login", status_code=303)
    with db() as conn:
        conn.execute("UPDATE madrasas SET status='rejected' WHERE id=?", (mid,))
    return RedirectResponse("/admin", status_code=303)


@app.post("/admin/{mid}/delete")
def admin_delete(mid: int, request: Request):
    if request.state.role != "master":
        return RedirectResponse("/login", status_code=303)
    if mid == 1:
        return RedirectResponse("/admin?error=default", status_code=303)
    with db() as conn:
        conn.execute("DELETE FROM fees WHERE madrasa_id=?", (mid,))
        conn.execute("DELETE FROM attendance WHERE madrasa_id=?", (mid,))
        conn.execute("DELETE FROM students WHERE madrasa_id=?", (mid,))
        conn.execute("DELETE FROM madrasas WHERE id=?", (mid,))
    return RedirectResponse("/admin", status_code=303)


# ---- Stats ----
@app.get("/api/stats")
def stats(request: Request):
    mid = request.state.madrasa_id
    with db() as conn:
        total = conn.execute("SELECT COUNT(*) FROM students WHERE madrasa_id=?", (mid,)).fetchone()[0]
        active = conn.execute("SELECT COUNT(*) FROM students WHERE madrasa_id=? AND status='active'", (mid,)).fetchone()[0]
        fee = conn.execute("SELECT COALESCE(SUM(actual_amount),0), COALESCE(SUM(paid_amount),0) FROM fees WHERE madrasa_id=?", (mid,)).fetchone()
        today = datetime.now().strftime("%Y-%m-%d")
        att = conn.execute("SELECT COUNT(*) FROM attendance WHERE madrasa_id=? AND date=?", (mid, today)).fetchone()[0]
    return {"total": total, "active": active, "total_actual": fee[0], "total_paid": fee[1], "total_balance": max(fee[0] - fee[1], 0), "attendance_today": att}


# ---- Students ----
@app.get("/api/students")
def list_students(request: Request, q: str = ""):
    mid = request.state.madrasa_id
    with db() as conn:
        if q:
            rows = conn.execute(
                "SELECT * FROM students WHERE madrasa_id=? AND (name LIKE ? OR father_name LIKE ? OR class_name LIKE ?) ORDER BY id DESC",
                (mid, f"%{q}%", f"%{q}%", f"%{q}%"),
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM students WHERE madrasa_id=? ORDER BY id DESC", (mid,)).fetchall()
    return [dict(r) for r in rows]


@app.post("/api/students")
def add_student(
    request: Request,
    name: str = Form(...),
    father_name: str = Form(""),
    class_name: str = Form(""),
    phone: str = Form(""),
    address: str = Form(""),
    age: str = Form(""),
    gender: str = Form(""),
    academic_year: str = Form(""),
):
    mid = request.state.madrasa_id
    with db() as conn:
        conn.execute(
            "INSERT INTO students (madrasa_id, name, father_name, class_name, phone, address, age, gender, academic_year) VALUES (?,?,?,?,?,?,?,?,?)",
            (mid, name, father_name, class_name, phone, address, age, gender, academic_year),
        )
    return {"ok": True}


@app.post("/api/students/{sid}/edit")
def edit_student(
    request: Request,
    sid: int,
    name: str = Form(...),
    father_name: str = Form(""),
    class_name: str = Form(""),
    phone: str = Form(""),
    address: str = Form(""),
    age: str = Form(""),
    gender: str = Form(""),
    academic_year: str = Form(""),
    status: str = Form("active"),
):
    mid = request.state.madrasa_id
    with db() as conn:
        conn.execute(
            "UPDATE students SET name=?, father_name=?, class_name=?, phone=?, address=?, age=?, gender=?, academic_year=?, status=? WHERE id=? AND madrasa_id=?",
            (name, father_name, class_name, phone, address, age, gender, academic_year, status, sid, mid),
        )
    return {"ok": True}


@app.post("/api/students/{sid}/delete")
def delete_student(request: Request, sid: int):
    mid = request.state.madrasa_id
    with db() as conn:
        conn.execute("DELETE FROM fees WHERE student_id=? AND madrasa_id=?", (sid, mid))
        conn.execute("DELETE FROM attendance WHERE student_id=? AND madrasa_id=?", (sid, mid))
        conn.execute("DELETE FROM students WHERE id=? AND madrasa_id=?", (sid, mid))
    return {"ok": True}


@app.get("/api/students/{sid}/profile")
def student_profile(request: Request, sid: int):
    mid = request.state.madrasa_id
    with db() as conn:
        student = conn.execute("SELECT * FROM students WHERE id=? AND madrasa_id=?", (sid, mid)).fetchone()
        if not student:
            return {"ok": False, "error": "not_found"}
        attendance = conn.execute(
            "SELECT date, status FROM attendance WHERE student_id=? AND madrasa_id=? ORDER BY date DESC", (sid, mid)
        ).fetchall()
        fees = conn.execute(
            "SELECT * FROM fees WHERE student_id=? AND madrasa_id=? ORDER BY month DESC", (sid, mid)
        ).fetchall()
    return {"ok": True, "student": dict(student), "attendance": [dict(r) for r in attendance], "fees": [dict(r) for r in fees]}


# ---- Attendance ----
def is_holiday(date_str):
    """Sunday = weekly holiday."""
    try:
        return datetime.strptime(date_str, "%Y-%m-%d").weekday() == 6
    except ValueError:
        return False


@app.get("/api/classes")
def list_classes(request: Request):
    mid = request.state.madrasa_id
    with db() as conn:
        rows = conn.execute(
            "SELECT DISTINCT class_name FROM students WHERE madrasa_id=? AND status='active' AND class_name != '' ORDER BY class_name", (mid,)
        ).fetchall()
    return [r["class_name"] for r in rows]


@app.get("/api/attendance")
def get_attendance(request: Request, date: str = "", class_name: str = ""):
    mid = request.state.madrasa_id
    with db() as conn:
        if class_name:
            students = conn.execute(
                "SELECT * FROM students WHERE madrasa_id=? AND status='active' AND class_name=? ORDER BY class_name, name", (mid, class_name)
            ).fetchall()
        else:
            students = conn.execute(
                "SELECT * FROM students WHERE madrasa_id=? AND status='active' ORDER BY class_name, name", (mid,)
            ).fetchall()
        marks = {}
        if date:
            rows = conn.execute(
                "SELECT student_id, status FROM attendance WHERE madrasa_id=? AND date=?", (mid, date)
            ).fetchall()
            marks = {r["student_id"]: r["status"] for r in rows}
    holiday = is_holiday(date)
    result = []
    for s in students:
        status = marks.get(s["id"], "unmarked")
        if holiday:
            status = "holiday"
        result.append({
            "id": s["id"],
            "name": s["name"],
            "class_name": s["class_name"],
            "status": status,
        })
    return {"date": date, "holiday": holiday, "students": result}


@app.post("/api/attendance/mark")
def mark_attendance(request: Request, date: str = Form(...), payload: str = Form(...)):
    mid = request.state.madrasa_id
    # date validation: must be a real YYYY-MM-DD date (rejects not-a-date, 2026-13-01, etc.)
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        return {"ok": False, "count": 0, "error": "invalid_date"}
    if is_holiday(date):
        return {"ok": False, "count": 0, "error": "holiday"}
    marks = json.loads(payload)
    allowed = {"present", "absent", "late"}
    saved = 0
    with db() as conn:
        for m in marks:
            try:
                sid = int(m["student_id"])
            except (KeyError, ValueError, TypeError):
                continue
            status = m.get("status", "present")
            if status not in allowed:
                continue
            # sirf usi madrasa ke students ka data save karo
            row = conn.execute("SELECT id FROM students WHERE id=? AND madrasa_id=?", (sid, mid)).fetchone()
            if not row:
                continue
            conn.execute(
                """INSERT INTO attendance (madrasa_id, student_id, date, status) VALUES (?,?,?,?)
                   ON CONFLICT(student_id, date) DO UPDATE SET status=excluded.status""",
                (mid, sid, date, status),
            )
            saved += 1
    return {"ok": True, "count": saved}


@app.get("/api/attendance/summary")
def attendance_summary(request: Request, date: str = ""):
    mid = request.state.madrasa_id
    summary = {"present": 0, "absent": 0, "late": 0}
    with db() as conn:
        if date:
            if is_holiday(date):
                return summary
            row = conn.execute(
                "SELECT status, COUNT(*) c FROM attendance WHERE madrasa_id=? AND date=? GROUP BY status", (mid, date)
            ).fetchall()
            for r in row:
                summary[r["status"]] = r["c"]
        else:
            row = conn.execute(
                "SELECT status, date FROM attendance WHERE madrasa_id=?", (mid,)
            ).fetchall()
            for r in row:
                if is_holiday(r["date"]):
                    continue
                summary[r["status"]] = summary.get(r["status"], 0) + 1
    return summary


@app.get("/api/attendance/monthly")
def attendance_monthly(request: Request, month: str = "", class_name: str = ""):
    mid = request.state.madrasa_id
    with db() as conn:
        if class_name:
            students = conn.execute(
                "SELECT id, name, class_name FROM students WHERE madrasa_id=? AND status='active' AND class_name=? ORDER BY class_name, name", (mid, class_name)
            ).fetchall()
        else:
            students = conn.execute(
                "SELECT id, name, class_name FROM students WHERE madrasa_id=? AND status='active' ORDER BY class_name, name", (mid,)
            ).fetchall()
        rows = conn.execute(
            "SELECT student_id, status, date FROM attendance WHERE madrasa_id=? AND date LIKE ?",
            (mid, month + "%"),
        ).fetchall()
    counts = {}
    for r in rows:
        if is_holiday(r["date"]):
            continue
        counts.setdefault(r["student_id"], {}).setdefault(r["status"], 0)
        counts[r["student_id"]][r["status"]] += 1
    result = []
    for s in students:
        c = counts.get(s["id"], {})
        result.append({
            "id": s["id"],
            "name": s["name"],
            "class_name": s["class_name"],
            "present": c.get("present", 0),
            "absent": c.get("absent", 0),
            "late": c.get("late", 0),
        })
    return {"month": month, "students": result}


# ---- Fees ----
@app.get("/api/fees")
def get_fees(request: Request, month: str = ""):
    mid = request.state.madrasa_id
    with db() as conn:
        students = conn.execute(
            "SELECT * FROM students WHERE madrasa_id=? AND status='active' ORDER BY class_name, name", (mid,)
        ).fetchall()
        fees = {}
        if month:
            rows = conn.execute(
                "SELECT * FROM fees WHERE madrasa_id=? AND month=?", (mid, month)
            ).fetchall()
            for r in rows:
                fees[r["student_id"]] = dict(r)
    result = []
    for s in students:
        f = fees.get(s["id"])
        actual = f["actual_amount"] if f else 0
        paid = f["paid_amount"] if f else 0
        balance = max(actual - paid, 0)
        if not f or actual == 0:
            status = "unset"
        elif balance <= 0:
            status = "paid"
        elif paid > 0:
            status = "partial"
        else:
            status = "unpaid"
        result.append({
            "id": s["id"],
            "name": s["name"],
            "class_name": s["class_name"],
            "actual_amount": actual,
            "paid_amount": paid,
            "balance": balance,
            "remarks": f["remarks"] if f else "",
            "status": status,
        })
    return {"month": month, "students": result}


@app.post("/api/fees/set")
def set_fee(
    request: Request,
    student_id: int = Form(...),
    month: str = Form(...),
    actual_amount: float = Form(...),
):
    mid = request.state.madrasa_id
    with db() as conn:
        conn.execute(
            """INSERT INTO fees (madrasa_id, student_id, month, actual_amount) VALUES (?,?,?,?)
               ON CONFLICT(student_id, month) DO UPDATE SET actual_amount=excluded.actual_amount""",
            (mid, student_id, month, actual_amount),
        )
    return {"ok": True}


@app.post("/api/fees/pay")
def pay_fee(
    request: Request,
    student_id: int = Form(...),
    month: str = Form(...),
    amount: float = Form(...),
    remarks: str = Form(""),
):
    mid = request.state.madrasa_id
    with db() as conn:
        conn.execute(
            """INSERT INTO fees (madrasa_id, student_id, month, paid_amount, remarks) VALUES (?,?,?,?,?)
               ON CONFLICT(student_id, month) DO UPDATE SET
                 paid_amount = paid_amount + excluded.paid_amount,
                 remarks = CASE WHEN excluded.remarks != '' THEN excluded.remarks ELSE fees.remarks END,
                 updated_at = datetime('now')""",
            (mid, student_id, month, amount, remarks),
        )
    return {"ok": True}


@app.post("/api/fees/remarks")
def set_remarks(
    request: Request,
    student_id: int = Form(...),
    month: str = Form(...),
    remarks: str = Form(""),
):
    mid = request.state.madrasa_id
    with db() as conn:
        conn.execute(
            """INSERT INTO fees (madrasa_id, student_id, month, remarks) VALUES (?,?,?,?)
               ON CONFLICT(student_id, month) DO UPDATE SET remarks=excluded.remarks""",
            (mid, student_id, month, remarks),
        )
    return {"ok": True}


@app.post("/api/fees/delete")
def delete_fee(request: Request, student_id: int = Form(...), month: str = Form(...)):
    mid = request.state.madrasa_id
    with db() as conn:
        conn.execute("DELETE FROM fees WHERE madrasa_id=? AND student_id=? AND month=?", (mid, student_id, month))
    return {"ok": True}


@app.get("/api/fees/summary")
def fees_summary(request: Request, month: str = ""):
    mid = request.state.madrasa_id
    with db() as conn:
        total_students = conn.execute(
            "SELECT COUNT(*) FROM students WHERE madrasa_id=? AND status='active'", (mid,)
        ).fetchone()[0]
        if month:
            row = conn.execute(
                """SELECT COUNT(*), COALESCE(SUM(f.actual_amount),0), COALESCE(SUM(f.paid_amount),0)
                   FROM fees f JOIN students s ON f.student_id = s.id
                   WHERE f.madrasa_id=? AND f.month=? AND s.status='active'""", (mid, month)
            ).fetchone()
        else:
            row = conn.execute(
                """SELECT COUNT(*), COALESCE(SUM(f.actual_amount),0), COALESCE(SUM(f.paid_amount),0)
                   FROM fees f JOIN students s ON f.student_id = s.id
                   WHERE f.madrasa_id=? AND s.status='active'""", (mid,)
            ).fetchone()
    total_actual = row[1]
    total_paid = row[2]
    return {
        "total_students": total_students,
        "total_actual": total_actual,
        "total_paid": total_paid,
        "total_balance": max(total_actual - total_paid, 0),
    }


@app.get("/api/fees/history")
def fees_history(request: Request, student_id: int):
    mid = request.state.madrasa_id
    with db() as conn:
        rows = conn.execute(
            "SELECT * FROM fees WHERE madrasa_id=? AND student_id=? ORDER BY month DESC", (mid, student_id)
        ).fetchall()
    return [dict(r) for r in rows]
