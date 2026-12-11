import sqlite3
import os
from datetime import datetime

DB_DIR = os.path.join(os.path.expanduser("~"), "FastMoon")
DB_PATH = os.path.join(DB_DIR, "FastMoon.db")


def init_db():
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS exams (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            duration INTEGER,
            owner TEXT,
            imported INTEGER DEFAULT 0,
            created_at TEXT NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            exam_id INTEGER NOT NULL,
            text TEXT NOT NULL,
            option_a TEXT, option_b TEXT, option_c TEXT, option_d TEXT,
            correct TEXT NOT NULL,
            FOREIGN KEY (exam_id) REFERENCES exams(id) ON DELETE CASCADE
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            exam_id INTEGER NOT NULL,
            username TEXT NOT NULL,
            score INTEGER NOT NULL,
            total INTEGER NOT NULL,
            taken_at TEXT NOT NULL,
            FOREIGN KEY (exam_id) REFERENCES exams(id) ON DELETE CASCADE
        )
    """)
    conn.commit()
    conn.close()


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# ------------- Exam -------------
def create_exam(title, description, duration, owner=None, imported=0):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO exams (title, description, duration, owner, imported, created_at) "
        "VALUES (?,?,?,?,?,?)",
        (title, description, duration, owner, imported,
         datetime.now().isoformat(timespec="seconds")),
    )
    eid = cur.lastrowid
    conn.commit(); conn.close()
    return eid


def list_exams():
    conn = get_connection()
    rows = conn.execute(
        "SELECT id,title,description,duration,owner,imported,created_at "
        "FROM exams ORDER BY id DESC").fetchall()
    conn.close()
    return rows


def get_exam(exam_id):
    conn = get_connection()
    row = conn.execute(
        "SELECT id,title,description,duration,owner,imported FROM exams WHERE id=?",
        (exam_id,)).fetchone()
    conn.close()
    return row


def delete_exam(exam_id):
    conn = get_connection()
    conn.execute("DELETE FROM exams WHERE id=?", (exam_id,))
    conn.commit(); conn.close()


# ------------- Question -------------
def add_question(exam_id, text, a, b, c, d, correct):
    conn = get_connection()
    conn.execute(
        "INSERT INTO questions (exam_id,text,option_a,option_b,option_c,option_d,correct) "
        "VALUES (?,?,?,?,?,?,?)", (exam_id, text, a, b, c, d, correct))
    conn.commit(); conn.close()


def list_questions(exam_id):
    conn = get_connection()
    rows = conn.execute(
        "SELECT id,text,option_a,option_b,option_c,option_d,correct "
        "FROM questions WHERE exam_id=? ORDER BY id", (exam_id,)).fetchall()
    conn.close()
    return rows


def delete_question(qid):
    conn = get_connection()
    conn.execute("DELETE FROM questions WHERE id=?", (qid,))
    conn.commit(); conn.close()


# ------------- Import -------------
def import_exam(payload, username):
    """درج آزمونِ decode‌شده در دیتابیس"""
    eid = create_exam(
        payload["title"],
        payload.get("desc", ""),
        int(payload["dur"]),
        owner=username,
        imported=1,
    )
    for q in payload["qs"]:
        add_question(eid, q["text"], q["a"], q["b"], q["c"], q["d"], q["correct"])
    return eid


# ------------- Attempts -------------
def save_attempt(exam_id, username, score, total):
    conn = get_connection()
    conn.execute(
        "INSERT INTO attempts (exam_id,username,score,total,taken_at) "
        "VALUES (?,?,?,?,?)",
        (exam_id, username, score, total,
         datetime.now().isoformat(timespec="seconds")))
    conn.commit(); conn.close()


def list_attempts(exam_id=None):
    conn = get_connection()
    if exam_id:
        rows = conn.execute(
            "SELECT username,score,total,taken_at FROM attempts "
            "WHERE exam_id=? ORDER BY id DESC", (exam_id,)).fetchall()
    else:
        rows = conn.execute(
            "SELECT exam_id,username,score,total,taken_at FROM attempts "
            "ORDER BY id DESC").fetchall()
    conn.close()
    return rows
# ------------- Statistics -------------
def get_exam_stats(exam_id):
    """آمار یک آزمون: تعداد سوال، تعداد شرکت‌کننده، میانگین، بهترین"""
    conn = get_connection()
    row = conn.execute(
        "SELECT COUNT(*), COALESCE(AVG(score*100.0/total),0), "
        "COALESCE(MAX(score*100.0/total),0) "
        "FROM attempts WHERE exam_id=?", (exam_id,)).fetchone()
    qcount = conn.execute(
        "SELECT COUNT(*) FROM questions WHERE exam_id=?", (exam_id,)).fetchone()[0]
    conn.close()
    attempts, avg, best = row
    return {
        "questions": qcount,
        "attempts": attempts,
        "avg_score": round(avg, 1),
        "best_score": round(best, 1),
    }


def get_leaderboard(exam_id=None, limit=50):
    """بهترین نمرات؛ اگر exam_id داده شود فقط همان آزمون"""
    conn = get_connection()
    if exam_id:
        rows = conn.execute(
            "SELECT username, score, total, "
            "ROUND(score*100.0/total,1) AS pct, taken_at "
            "FROM attempts WHERE exam_id=? ORDER BY pct DESC, taken_at ASC LIMIT ?",
            (exam_id, limit)).fetchall()
    else:
        rows = conn.execute(
            "SELECT username, score, total, "
            "ROUND(score*100.0/total,1) AS pct, taken_at "
            "FROM attempts ORDER BY pct DESC, taken_at ASC LIMIT ?",
            (limit,)).fetchall()
    conn.close()
    return rows


def export_attempts_csv(path):
    """خروجی CSV از همه نمرات"""
    import csv
    conn = get_connection()
    rows = conn.execute(
        "SELECT a.id, e.title, a.username, a.score, a.total, a.taken_at "
        "FROM attempts a JOIN exams e ON e.id=a.exam_id "
        "ORDER BY a.id").fetchall()
    conn.close()
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "exam_title", "username", "score", "total", "taken_at"])
        w.writerows(rows)
    return len(rows)