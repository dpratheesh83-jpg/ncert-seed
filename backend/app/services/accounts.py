"""SQLite-backed account, bearer-token, and study-event helpers for the MVP."""
from __future__ import annotations
import hashlib
import hmac
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4
import jwt
from app.config import ADMIN_EMAILS, DB_PATH, JWT_SECRET, JWT_TTL_MINUTES

PBKDF2_ITERATIONS = 310_000

@contextmanager
def _connect():
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def init_db() -> None:
    with _connect() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                password_salt TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS study_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                exam TEXT NOT NULL,
                subject TEXT NOT NULL,
                language TEXT NOT NULL,
                question TEXT NOT NULL,
                topic TEXT,
                grounded INTEGER NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_study_events_user_created
                ON study_events(user_id, created_at);
        """)

def _password_hash(password: str, salt: bytes | None = None) -> tuple[str, str]:
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, PBKDF2_ITERATIONS)
    return digest.hex(), salt.hex()

def create_user(email: str, password: str) -> dict:
    email = email.strip().casefold()
    password_hash, salt = _password_hash(password)
    user_id = str(uuid4())
    init_db()
    try:
        with _connect() as conn:
            conn.execute("INSERT INTO users(id,email,password_hash,password_salt,created_at) VALUES(?,?,?,?,?)",
                (user_id, email, password_hash, salt, datetime.now(timezone.utc).isoformat()))
    except sqlite3.IntegrityError as exc:
        raise ValueError("An account with this email already exists") from exc
    return {"id": user_id, "email": email}

def authenticate_user(email: str, password: str) -> dict | None:
    init_db()
    with _connect() as conn:
        row = conn.execute("SELECT id,email,password_hash,password_salt FROM users WHERE email = ?", (email.strip().casefold(),)).fetchone()
    if not row:
        # Perform comparable work for unknown accounts to reduce timing leakage.
        _password_hash(password, bytes(16))
        return None
    digest, _ = _password_hash(password, bytes.fromhex(row["password_salt"]))
    if not hmac.compare_digest(digest, row["password_hash"]):
        return None
    return {"id": row["id"], "email": row["email"]}

def issue_token(user: dict) -> str:
    now = datetime.now(timezone.utc)
    return jwt.encode({"sub": user["id"], "email": user["email"], "iat": now,
                       "exp": now + timedelta(minutes=JWT_TTL_MINUTES)}, JWT_SECRET, algorithm="HS256")

def decode_token(token: str) -> dict | None:
    try:
        return jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
    except jwt.InvalidTokenError:
        return None

def get_user(user_id: str) -> dict | None:
    init_db()
    with _connect() as conn:
        row = conn.execute("SELECT id,email,created_at FROM users WHERE id = ?", (user_id,)).fetchone()
    if not row:
        return None
    return {"id": row["id"], "email": row["email"], "created_at": row["created_at"],
            "is_admin": row["email"].casefold() in ADMIN_EMAILS}

def record_study_event(user_id: str, exam: str, subject: str, language: str,
                       question: str, topic: str | None, grounded: bool) -> None:
    init_db()
    with _connect() as conn:
        conn.execute("INSERT INTO study_events(user_id,exam,subject,language,question,topic,grounded,created_at) VALUES(?,?,?,?,?,?,?,?)",
            (user_id, exam, subject, language, question[:2000], topic, int(grounded), datetime.now(timezone.utc).isoformat()))

def study_progress(user_id: str) -> dict:
    init_db()
    with _connect() as conn:
        total = conn.execute("SELECT COUNT(*) FROM study_events WHERE user_id = ?", (user_id,)).fetchone()[0]
        grounded = conn.execute("SELECT COUNT(*) FROM study_events WHERE user_id = ? AND grounded=1", (user_id,)).fetchone()[0]
        topics = conn.execute("SELECT topic,COUNT(*) AS count FROM study_events WHERE user_id = ? AND topic IS NOT NULL GROUP BY topic ORDER BY count DESC, topic LIMIT 20", (user_id,)).fetchall()
        recent = conn.execute("SELECT exam,subject,language,question,topic,grounded,created_at FROM study_events WHERE user_id = ? ORDER BY id DESC LIMIT 10", (user_id,)).fetchall()
    return {"questions_asked": total, "grounded_answers": grounded,
            "topics": [{"topic": row["topic"], "count": row["count"]} for row in topics],
            "recent": [dict(row) for row in recent]}
