import sqlite3
import hashlib
import os
import hmac
import json
import secrets
from pathlib import Path
from contextlib import closing

DB_NAME = str(Path(__file__).resolve().parent / "fitness_app.db")
UPLOAD_DIR = str(Path(__file__).resolve().parent / "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)


def connect():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = connect()
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS videos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            exercise TEXT,
            filename TEXT NOT NULL,
            score TEXT,
            reps INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    c.execute("""CREATE TABLE IF NOT EXISTS reminders (
        user_id INTEGER PRIMARY KEY REFERENCES users(id),
        settings TEXT NOT NULL
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS fms_analyses (
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, exercise TEXT NOT NULL,
        sagittal_filename TEXT NOT NULL, frontal_filename TEXT NOT NULL, result_json TEXT NOT NULL,
        llm_status TEXT, llm_text TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )""")
    conn.commit()
    conn.close()


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 600000).hex()
    return f"pbkdf2_sha256${salt}${digest}"


def register_user(email: str, password: str) -> bool:
    conn = connect()
    c = conn.cursor()
    try:
        c.execute(
            "INSERT INTO users (email, password_hash) VALUES (?, ?)",
            (email.strip(), hash_password(password)),
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def login_user(email: str, password: str):
    conn = connect()
    c = conn.cursor()
    try:
        row = c.execute("SELECT id, email, password_hash FROM users WHERE email = ?", (email.strip(),)).fetchone()
        if not row:
            return None
        stored = row[2]
        if stored.startswith("pbkdf2_sha256$"):
            _, salt, digest = stored.split("$")
            actual = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 600000).hex()
            valid = hmac.compare_digest(actual, digest)
        else:
            valid = hmac.compare_digest(hashlib.sha256(password.encode()).hexdigest(), stored)
            if valid:
                c.execute("UPDATE users SET password_hash=? WHERE id=?", (hash_password(password), row[0]))
                conn.commit()
        return row[:2] if valid else None
    finally:
        conn.close()


def save_video_record(user_id: int, exercise: str, filename: str, score: str, reps: int = 0):
    conn = connect()
    c = conn.cursor()
    c.execute(
        "INSERT INTO videos (user_id, exercise, filename, score, reps) VALUES (?, ?, ?, ?, ?)",
        (user_id, exercise, filename, score, reps),
    )
    conn.commit()
    conn.close()


def get_user_videos(user_id: int):
    conn = connect()
    c = conn.cursor()
    c.execute(
        "SELECT exercise, filename, score, reps, created_at FROM videos WHERE user_id = ? ORDER BY created_at DESC",
        (user_id,),
    )
    rows = c.fetchall()
    conn.close()
    return rows


def load_reminder(user_id):
    from reminder_data import DEFAULT_SETTINGS, validate_settings
    with closing(connect()) as conn:
        row = conn.execute("SELECT settings FROM reminders WHERE user_id=?", (user_id,)).fetchone()
    return validate_settings(json.loads(row[0])) if row else dict(DEFAULT_SETTINGS, days=list(DEFAULT_SETTINGS['days']))


def save_reminder(user_id, settings):
    from reminder_data import validate_settings
    clean = validate_settings(settings)
    with closing(connect()) as conn, conn:
        conn.execute("INSERT INTO reminders(user_id, settings) VALUES (?, ?) ON CONFLICT(user_id) DO UPDATE SET settings=excluded.settings", (user_id, json.dumps(clean)))
    return clean


def store_video(user_id, exercise, original_name, content, score, reps):
    suffix = Path(original_name).suffix.lower()
    if suffix not in {'.mp4', '.avi', '.mov', '.mkv'}:
        raise ValueError('Nieobsługiwany format pliku.')
    name = f'user_{user_id}_{secrets.token_hex(16)}{suffix}'
    path = Path(UPLOAD_DIR) / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    try:
        save_video_record(user_id, exercise, name, score, reps)
    except Exception:
        path.unlink(missing_ok=True)
        raise
    return name


def save_fms_analysis(user_id: int, exercise: str, sagittal_filename: str, frontal_filename: str, result_json: dict, llm_result: dict):
    """Zapisuje kompletny wynik FMS i ocenę LLM pod właścicielem analizy."""
    payload = json.dumps(result_json, ensure_ascii=False)
    with closing(connect()) as conn, conn:
        cur = conn.execute("INSERT INTO fms_analyses(user_id, exercise, sagittal_filename, frontal_filename, result_json, llm_status, llm_text) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (user_id, exercise, sagittal_filename, frontal_filename, payload, llm_result.get('status'), llm_result.get('text')))
        return cur.lastrowid

def get_user_fms_analyses(user_id: int):
    with closing(connect()) as conn:
        return conn.execute("SELECT id, exercise, sagittal_filename, frontal_filename, result_json, llm_status, llm_text, created_at FROM fms_analyses WHERE user_id=? ORDER BY created_at DESC, id DESC", (user_id,)).fetchall()
