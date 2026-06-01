import json
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

DATA_DIR = Path.home() / ".devlog"
DB_PATH = DATA_DIR / "devlog.db"


def _get_db() -> sqlite3.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute(
        """CREATE TABLE IF NOT EXISTS entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            content TEXT NOT NULL,
            tags TEXT DEFAULT '[]',
            created_at TEXT NOT NULL DEFAULT (datetime('now'))
        )"""
    )
    return conn


def add_entry(content: str, tags: list[str] | None = None, date: str | None = None) -> dict:
    date = date or datetime.now().strftime("%Y-%m-%d")
    tags_json = json.dumps(tags or [])
    conn = _get_db()
    conn.execute(
        "INSERT INTO entries (date, content, tags) VALUES (?, ?, ?)",
        (date, content, tags_json),
    )
    conn.commit()
    row = conn.execute("SELECT * FROM entries ORDER BY id DESC LIMIT 1").fetchone()
    conn.close()
    return dict(row)


def list_entries(
    date: str | None = None,
    tag: str | None = None,
    week: bool = False,
    limit: int = 20,
) -> list[dict]:
    conn = _get_db()
    query = "SELECT * FROM entries WHERE 1=1"
    params: list = []

    if date:
        query += " AND date = ?"
        params.append(date)
    elif week:
        today = datetime.now().date()
        start = today - timedelta(days=today.weekday())
        end = start + timedelta(days=6)
        query += " AND date BETWEEN ? AND ?"
        params.extend([start.isoformat(), end.isoformat()])

    if tag:
        query += " AND tags LIKE ?"
        params.append(f'%"{tag}"%')

    query += " ORDER BY date DESC, id DESC LIMIT ?"
    params.append(limit)

    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def search_entries(keyword: str, limit: int = 30) -> list[dict]:
    conn = _get_db()
    rows = conn.execute(
        "SELECT * FROM entries WHERE content LIKE ? ORDER BY date DESC, id DESC LIMIT ?",
        (f"%{keyword}%", limit),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def delete_entry(entry_id: int) -> bool:
    conn = _get_db()
    cursor = conn.execute("DELETE FROM entries WHERE id = ?", (entry_id,))
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    return deleted


def stats() -> dict:
    conn = _get_db()
    total = conn.execute("SELECT COUNT(*) as c FROM entries").fetchone()["c"]
    days = conn.execute("SELECT COUNT(DISTINCT date) as c FROM entries").fetchone()["c"]
    streak = _calc_streak(conn)
    top_tags = conn.execute(
        "SELECT tags FROM entries"
    ).fetchall()

    tag_counts: dict[str, int] = {}
    for row in top_tags:
        for t in json.loads(row["tags"]):
            tag_counts[t] = tag_counts.get(t, 0) + 1
    sorted_tags = sorted(tag_counts.items(), key=lambda x: x[1], reverse=True)[:10]

    conn.close()
    return {
        "total_entries": total,
        "total_days": days,
        "current_streak": streak,
        "top_tags": sorted_tags,
    }


def _calc_streak(conn: sqlite3.Connection) -> int:
    dates = conn.execute(
        "SELECT DISTINCT date FROM entries ORDER BY date DESC"
    ).fetchall()
    if not dates:
        return 0
    dates = [datetime.strptime(r["date"], "%Y-%m-%d").date() for r in dates]
    today = datetime.now().date()
    streak = 0
    check = today
    for d in dates:
        if d == check:
            streak += 1
            check -= timedelta(days=1)
        elif d < check:
            break
    return streak