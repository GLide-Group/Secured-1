import sqlite3
import os
from datetime import datetime

DB_DIR = os.path.join(os.path.expanduser("~"), "FastMoon")
DB_PATH = os.path.join(DB_DIR, "FastMoon.db")


def init_db():
    """ساخت پوشه و جداول در صورت نبود"""
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # جدول امتحانات
    cur.execute("""
        CREATE TABLE IF NOT EXISTS exams (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            title       TEXT NOT NULL,
            description TEXT,
            duration    INTEGER,           -- دقیقه
            created_at  TEXT NOT NULL
        )
    """)

    # جدول سوالات
    cur.execute("""
        CREATE TABLE IF NOT EXISTS questions (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            exam_id     INTEGER NOT NULL,
            text        TEXT NOT NULL,
            option_a    TEXT NOT NULL,
            option_b    TEXT NOT NULL,
            option_c    TEXT NOT NULL,
            option_d    TEXT NOT NULL,
            correct     TEXT NOT NULL,     -- A/B/C/D
            FOREIGN KEY (exam_id) REFERENCES exams(id) ON DELETE CASCADE
        )
    """)

    conn.commit()
    conn.close()


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# ---------- Exam CRUD ----------
def create_exam(title, description, duration):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO exams (title, description, duration, created_at) VALUES (?,?,?,?)",
        (title, description, duration, datetime.now().isoformat(timespec="seconds")),
    )
    exam_id = cur.lastrowid
    conn.commit()
    conn.close()
    return exam_id


def list_exams():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, title, description, duration, created_at FROM exams ORDER BY id DESC")
    rows = cur.fetchall()
    conn.close()
    return rows


def delete_exam(exam_id):
    conn = get_connection()
    conn.execute("DELETE FROM exams WHERE id = ?", (exam_id,))
    conn.commit()
    conn.close()


# ---------- Question CRUD ----------
def add_question(exam_id, text, a, b, c, d, correct):
    conn = get_connection()
    conn.execute(
        """INSERT INTO questions
           (exam_id, text, option_a, option_b, option_c, option_d, correct)
           VALUES (?,?,?,?,?,?,?)""",
        (exam_id, text, a, b, c, d, correct),
    )
    conn.commit()
    conn.close()


def list_questions(exam_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT id, text, option_a, option_b, option_c, option_d, correct "
        "FROM questions WHERE exam_id = ? ORDER BY id",
        (exam_id,),
    )
    rows = cur.fetchall()
    conn.close()
    return rows


def delete_question(qid):
    conn = get_connection()
    conn.execute("DELETE FROM questions WHERE id = ?", (qid,))
    conn.commit()
    conn.close()