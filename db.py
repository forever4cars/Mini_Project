"""
db.py - Database setup and helper functions
All files including database.db live in the same folder as this script.
"""

import sqlite3
import os

# database.db is created in the same folder as db.py
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH  = os.path.join(BASE_DIR, "database.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn   = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            email         TEXT    UNIQUE NOT NULL,
            password_hash TEXT,
            google_id     TEXT    UNIQUE,
            name          TEXT,
            created_at    DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS stress_logs (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id          INTEGER NOT NULL,
            sleep            REAL    NOT NULL,
            study            REAL    NOT NULL,
            exercise         REAL    NOT NULL,
            social_media     REAL    NOT NULL,
            predicted_stress INTEGER NOT NULL,
            stress_label     TEXT    NOT NULL,
            date             DATE    DEFAULT (DATE('now')),
            created_at       DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    conn.commit()
    conn.close()
    print(f"[DB] Database ready at: {DB_PATH}")


def create_user(email, password_hash=None, google_id=None, name=None):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (email, password_hash, google_id, name) VALUES (?, ?, ?, ?)",
            (email, password_hash, google_id, name)
        )
        conn.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError:
        return None
    finally:
        conn.close()


def get_user_by_email(email):
    conn = get_connection()
    row  = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_user_by_google_id(google_id):
    conn = get_connection()
    row  = conn.execute("SELECT * FROM users WHERE google_id = ?", (google_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_user_by_id(user_id):
    conn = get_connection()
    row  = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def save_stress_log(user_id, sleep, study, exercise, social_media, predicted_stress, stress_label):
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO stress_logs
           (user_id, sleep, study, exercise, social_media, predicted_stress, stress_label)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (user_id, sleep, study, exercise, social_media, predicted_stress, stress_label)
    )
    conn.commit()
    log_id = cursor.lastrowid
    conn.close()
    return log_id


def get_stress_history(user_id, limit=20):
    conn = get_connection()
    rows = conn.execute(
        """SELECT sleep, study, exercise, social_media,
                  predicted_stress, stress_label, date, created_at
           FROM stress_logs
           WHERE user_id = ?
           ORDER BY created_at DESC
           LIMIT ?""",
        (user_id, limit)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]