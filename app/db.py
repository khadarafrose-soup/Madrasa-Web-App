import sqlite3
import os
import hashlib
from pathlib import Path
from contextlib import contextmanager

DB_PATH = Path(os.environ.get("DB_PATH", "/app/data/madrasa.db"))


def get_db():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout = 10000")
    return conn


@contextmanager
def db():
    conn = get_db()
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    conn = get_db()
    try:
        conn.execute("PRAGMA journal_mode = DELETE")
        # madrasas table (multi-tenant)
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS madrasas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                status TEXT DEFAULT 'pending',
                created_at TEXT DEFAULT (datetime('now'))
            )
            """
        )
        # students table
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                madrasa_id INTEGER NOT NULL DEFAULT 1,
                name TEXT NOT NULL,
                father_name TEXT,
                class_name TEXT,
                phone TEXT,
                address TEXT,
                admission_date TEXT DEFAULT (date('now')),
                status TEXT DEFAULT 'active'
            )
            """
        )
        # Migration: add madrasa_id if missing
        cols = [r[1] for r in conn.execute("PRAGMA table_info(students)").fetchall()]
        if "madrasa_id" not in cols:
            conn.execute("ALTER TABLE students ADD COLUMN madrasa_id INTEGER NOT NULL DEFAULT 1")
        if "age" not in cols:
            conn.execute("ALTER TABLE students ADD COLUMN age INTEGER")
        if "gender" not in cols:
            conn.execute("ALTER TABLE students ADD COLUMN gender TEXT")
        if "academic_year" not in cols:
            conn.execute("ALTER TABLE students ADD COLUMN academic_year TEXT")
        # attendance table
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                madrasa_id INTEGER NOT NULL DEFAULT 1,
                student_id INTEGER NOT NULL,
                date TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'present',
                created_at TEXT DEFAULT (datetime('now')),
                UNIQUE(student_id, date),
                FOREIGN KEY(student_id) REFERENCES students(id)
            )
            """
        )
        acols = [r[1] for r in conn.execute("PRAGMA table_info(attendance)").fetchall()]
        if "madrasa_id" not in acols:
            conn.execute("ALTER TABLE attendance ADD COLUMN madrasa_id INTEGER NOT NULL DEFAULT 1")
        # fees table
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS fees (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                madrasa_id INTEGER NOT NULL DEFAULT 1,
                student_id INTEGER NOT NULL,
                month TEXT NOT NULL,
                actual_amount REAL NOT NULL DEFAULT 0,
                paid_amount REAL NOT NULL DEFAULT 0,
                remarks TEXT,
                updated_at TEXT DEFAULT (datetime('now')),
                UNIQUE(student_id, month),
                FOREIGN KEY(student_id) REFERENCES students(id)
            )
            """
        )
        fcols = [r[1] for r in conn.execute("PRAGMA table_info(fees)").fetchall()]
        if "madrasa_id" not in fcols:
            conn.execute("ALTER TABLE fees ADD COLUMN madrasa_id INTEGER NOT NULL DEFAULT 1")
        if "actual_amount" not in fcols:
            conn.execute("ALTER TABLE fees ADD COLUMN actual_amount REAL DEFAULT 0")
        if "paid_amount" not in fcols:
            conn.execute("ALTER TABLE fees ADD COLUMN paid_amount REAL DEFAULT 0")
        if "remarks" not in fcols:
            conn.execute("ALTER TABLE fees ADD COLUMN remarks TEXT")
        if "updated_at" not in fcols:
            conn.execute("ALTER TABLE fees ADD COLUMN updated_at TEXT DEFAULT (datetime('now'))")
        # Migrate old 'amount' -> paid_amount / actual_amount (treat old records as fully paid)
        if "amount" in fcols:
            conn.execute("UPDATE fees SET paid_amount = amount WHERE paid_amount = 0")
            conn.execute("UPDATE fees SET actual_amount = amount WHERE actual_amount = 0")
            conn.execute("ALTER TABLE fees DROP COLUMN amount")
        # Ensure UNIQUE(student_id, month) so ON CONFLICT works (old tables lack it)
        conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_fees_student_month ON fees(student_id, month)")
        # Clean orphan records (fees/attendance for deleted students)
        conn.execute("DELETE FROM fees WHERE student_id NOT IN (SELECT id FROM students)")
        conn.execute("DELETE FROM attendance WHERE student_id NOT IN (SELECT id FROM students)")
        # Ensure default madrasa exists (id=1, Macca Masjid, approved)
        row = conn.execute("SELECT id FROM madrasas WHERE id=1").fetchone()
        if not row:
            default_name = os.environ.get("MADRASA_NAME", "Macca Masjid Deeniyat Madarasa")
            default_pass = os.environ.get("ADMIN_PASSWORD", "admin123")
            conn.execute(
                "INSERT INTO madrasas (id, name, username, password_hash, status) VALUES (1, ?, 'macca', ?, 'approved')",
                (default_name, hashlib.sha256(default_pass.encode()).hexdigest()),
            )
        conn.commit()
    finally:
        conn.close()
