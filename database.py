import sqlite3
import json
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "resume_matcher.db")


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            name       TEXT NOT NULL,
            email      TEXT UNIQUE NOT NULL,
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email  TEXT NOT NULL,
            job_title   TEXT NOT NULL,
            company     TEXT NOT NULL,
            status      TEXT DEFAULT 'saved',
            match_score INTEGER DEFAULT 0,
            notes       TEXT DEFAULT '',
            job_url     TEXT DEFAULT '',
            description TEXT DEFAULT '',
            created_at  TEXT DEFAULT (datetime('now')),
            updated_at  TEXT DEFAULT (datetime('now'))
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS saved_resumes (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email  TEXT NOT NULL,
            resume_name TEXT NOT NULL,
            parsed_json TEXT NOT NULL,
            created_at  TEXT DEFAULT (datetime('now'))
        )
    """)

    conn.commit()
    conn.close()


# ── User ops ──────────────────────────────────────────────────────────────────

def upsert_user(name: str, email: str) -> dict:
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        "INSERT OR IGNORE INTO users (name, email) VALUES (?, ?)",
        (name, email)
    )
    conn.commit()
    c.execute("SELECT * FROM users WHERE email = ?", (email,))
    row = dict(c.fetchone())
    conn.close()
    return row


def get_user(email: str) -> dict | None:
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE email = ?", (email,))
    row = c.fetchone()
    conn.close()
    return dict(row) if row else None


# ── Application ops ───────────────────────────────────────────────────────────

def save_application(user_email: str, job: dict, match_score: int = 0) -> int:
    conn = get_conn()
    c = conn.cursor()
    # Avoid duplicates
    c.execute(
        "SELECT id FROM applications WHERE user_email=? AND job_title=? AND company=?",
        (user_email, job.get("title", ""), job.get("company", ""))
    )
    existing = c.fetchone()
    if existing:
        conn.close()
        return existing["id"]

    c.execute("""
        INSERT INTO applications (user_email, job_title, company, match_score, job_url, description)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        user_email,
        job.get("title", ""),
        job.get("company", ""),
        match_score,
        job.get("url", ""),
        job.get("description", "")[:500],
    ))
    conn.commit()
    app_id = c.lastrowid
    conn.close()
    return app_id


def get_applications(user_email: str) -> list[dict]:
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        "SELECT * FROM applications WHERE user_email=? ORDER BY updated_at DESC",
        (user_email,)
    )
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def update_application_status(app_id: int, status: str, notes: str = None):
    conn = get_conn()
    c = conn.cursor()
    if notes is not None:
        c.execute(
            "UPDATE applications SET status=?, notes=?, updated_at=datetime('now') WHERE id=?",
            (status, notes, app_id)
        )
    else:
        c.execute(
            "UPDATE applications SET status=?, updated_at=datetime('now') WHERE id=?",
            (status, app_id)
        )
    conn.commit()
    conn.close()


def delete_application(app_id: int):
    conn = get_conn()
    conn.execute("DELETE FROM applications WHERE id=?", (app_id,))
    conn.commit()
    conn.close()


# ── Resume ops ────────────────────────────────────────────────────────────────

def save_resume(user_email: str, name: str, parsed: dict):
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        "INSERT INTO saved_resumes (user_email, resume_name, parsed_json) VALUES (?, ?, ?)",
        (user_email, name, json.dumps(parsed))
    )
    conn.commit()
    conn.close()


def get_resumes(user_email: str) -> list[dict]:
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        "SELECT * FROM saved_resumes WHERE user_email=? ORDER BY created_at DESC",
        (user_email,)
    )
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    for r in rows:
        r["parsed"] = json.loads(r["parsed_json"])
    return rows
