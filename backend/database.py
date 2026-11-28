import sqlite3
from pathlib import Path

from config import Config

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS soil_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    state_ut TEXT NOT NULL,
    city TEXT NOT NULL,
    region TEXT,
    soil_type TEXT,
    ph_min REAL, ph_max REAL, ph_avg REAL, ph_class TEXT,
    moisture_min REAL, moisture_max REAL, moisture_avg REAL, moisture_class TEXT,
    typical_crops TEXT,
    UNIQUE (state_ut, city)
);

CREATE TABLE IF NOT EXISTS soil_scans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    image_path TEXT,
    state_ut TEXT, city TEXT, crop TEXT, soil_type TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    status TEXT NOT NULL DEFAULT 'completed'
);

CREATE TABLE IF NOT EXISTS search_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    state_ut TEXT, city TEXT, crop TEXT, soil_type TEXT, matches INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS analysis_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    scan_id INTEGER NOT NULL REFERENCES soil_scans(id) ON DELETE CASCADE,
    visual_analysis TEXT,
    confidence REAL,
    recommendations TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_soil_state ON soil_data(state_ut);
CREATE INDEX IF NOT EXISTS idx_scans_user ON soil_scans(user_id);
CREATE INDEX IF NOT EXISTS idx_search_history_user ON search_history(user_id);
"""


def get_db():
    conn = sqlite3.connect(Config.DB_PATH, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    Path(Config.DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    conn = get_db()
    conn.executescript(SCHEMA)
    conn.commit()
    conn.close()


def query(sql, params=(), one=False):
    conn = get_db()
    rows = [dict(r) for r in conn.execute(sql, params).fetchall()]
    conn.close()
    if one:
        return rows[0] if rows else None
    return rows


def execute(sql, params=()):
    conn = get_db()
    cur = conn.execute(sql, params)
    conn.commit()
    lastid, count = cur.lastrowid, cur.rowcount
    conn.close()
    # Every successful insert/update/delete is snapshotted after commit.
    # The backup is deliberately outside the transaction so backup failures
    # cannot undo or block the user's database operation.
    try:
        from services.backup_service import create_backup
        create_backup()
    except Exception as backup_error:
        print("Backup warning:", backup_error)
    return lastid, count