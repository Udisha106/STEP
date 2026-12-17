"""Small SQLite database for tutor sessions and misconceptions."""
import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone

from . import config

DB_FILE = config.ROOT / "data" / "peerpath.db"


@contextmanager
def connect():
    db = sqlite3.connect(DB_FILE)
    db.row_factory = sqlite3.Row
    db.executescript("""
        CREATE TABLE IF NOT EXISTS sessions (id INTEGER PRIMARY KEY, learner TEXT, topic TEXT, quiz TEXT);
        CREATE TABLE IF NOT EXISTS graded (session_id INTEGER PRIMARY KEY);
        CREATE TABLE IF NOT EXISTS events (learner TEXT, concept TEXT, detail TEXT, correct INTEGER, created TEXT);
    """)
    try:
        with db:
            yield db
    finally:
        db.close()


def save_session(learner, topic, quiz):
    with connect() as db:
        return db.execute("INSERT INTO sessions (learner, topic, quiz) VALUES (?, ?, ?)",
                          (learner, topic, json.dumps(quiz, ensure_ascii=False))).lastrowid


def get_session(session_id):
    with connect() as db:
        row = db.execute("SELECT * FROM sessions WHERE id = ?", (session_id,)).fetchone()
    return dict(row, quiz=json.loads(row["quiz"])) if row else None


def first_attempt(session_id):
    """True only the first time a lesson's quiz is graded."""
    with connect() as db:
        return db.execute("INSERT OR IGNORE INTO graded VALUES (?)", (session_id,)).rowcount == 1


def add_event(learner, concept, detail, correct):
    with connect() as db:
        db.execute("INSERT INTO events VALUES (?, ?, ?, ?, ?)",
                   (learner, concept.strip().lower(), detail, int(correct),
                    datetime.now(timezone.utc).isoformat()))


def concepts():
    with connect() as db:
        return [r[0] for r in db.execute("SELECT DISTINCT concept FROM events LIMIT 50")]


def report(days=7):
    since = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()
    with connect() as db:
        rows = db.execute("SELECT * FROM events WHERE created >= ?", (since,)).fetchall()
    found = {}
    for row in rows:
        if row["correct"]:
            continue
        item = found.setdefault(row["concept"], {"learners": {}, "examples": []})
        item["learners"][row["learner"]] = item["learners"].get(row["learner"], 0) + 1
        if row["detail"] not in item["examples"] and len(item["examples"]) < 3:
            item["examples"].append(row["detail"])
    result = [{"concept": name, "learners": len(v["learners"]), "mistakes": sum(v["learners"].values()),
               "repeated_by": sum(n > 1 for n in v["learners"].values()), "examples": v["examples"]}
              for name, v in found.items()]
    return sorted(result, key=lambda r: (r["learners"], r["mistakes"]), reverse=True)
