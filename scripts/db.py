"""SQLite access helpers shared by the skill scripts."""
from __future__ import annotations

import sqlite3
from pathlib import Path

IDIOM_FIELDS = ("derivation", "example", "explanation", "pinyin", "word", "abbreviation", "pinyin_r", "first", "last")

DYNAMIC_COLUMNS = {
    "pinyin": "TEXT",
    "abbreviation": "TEXT",
    "explanation": "TEXT",
    "derivation": "TEXT",
    "example": "TEXT",
    "comprehensive_summary": "TEXT",
}

def connect_dictionary(path: Path) -> sqlite3.Connection:
    if not path.is_file():
        raise FileNotFoundError(f"词典数据库不存在: {path}")
    conn = sqlite3.connect(path)
    table = conn.execute("select name from sqlite_master where type='table' and name='idiom'").fetchone()
    if not table:
        conn.close()
        raise ValueError(f"词典数据库缺少 idiom 表: {path}")
    return conn


def connect_progress(path: Path) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.execute("""
create table if not exists learning_items (
    id integer primary key autoincrement, word text not null unique,
    added_at text not null, status text not null, difficulty text not null,
    note text not null default '', tags text not null default '',
    review_count integer not null default 0, last_reviewed_at text,
    next_review_at text not null, source_dictionary text not null,
    updated_at text
)""")
    conn.execute("""
create table if not exists review_logs (
    id integer primary key autoincrement, word text not null,
    reviewed_at text not null, result text not null, old_status text not null,
    new_status text not null, note text not null default ''
)""")
    _migrate_progress(conn)
    conn.commit()
    return conn


def _migrate_progress(conn: sqlite3.Connection) -> None:
    existing = {row[1] for row in conn.execute("PRAGMA table_info(learning_items)").fetchall()}
    if "updated_at" not in existing:
        conn.execute("ALTER TABLE learning_items ADD COLUMN updated_at text")
    for col, col_type in DYNAMIC_COLUMNS.items():
        if col not in existing:
            conn.execute(f"ALTER TABLE learning_items ADD COLUMN {col} {col_type}")
