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