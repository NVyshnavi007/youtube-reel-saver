import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "reels.db"


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS reels (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                video_id TEXT UNIQUE NOT NULL,
                url TEXT NOT NULL,
                title TEXT,
                channel TEXT,
                thumbnail_url TEXT,
                category TEXT DEFAULT 'Uncategorized',
                summary TEXT,
                saved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
    return True


def save_reel(meta: dict) -> dict | None:
    """Insert a reel from metadata dict. Returns the stored row or None if duplicate."""
    try:
        with get_conn() as conn:
            cur = conn.execute(
                """
                INSERT INTO reels (video_id, url, title, channel, thumbnail_url)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    meta["video_id"],
                    meta["url"],
                    meta.get("title"),
                    meta.get("channel"),
                    meta.get("thumbnail_url"),
                ),
            )
            row_id = cur.lastrowid
            row = conn.execute("SELECT * FROM reels WHERE id = ?", (row_id,)).fetchone()
            return dict(row) if row else None
    except sqlite3.IntegrityError:
        return None  # duplicate video_id


def list_reels() -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM reels ORDER BY saved_at DESC"
        ).fetchall()
        return [dict(r) for r in rows]


def delete_reel(reel_id: int) -> bool:
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM reels WHERE id = ?", (reel_id,))
        return cur.rowcount > 0


def update_category(reel_id: int, category: str) -> bool:
    with get_conn() as conn:
        cur = conn.execute(
            "UPDATE reels SET category = ? WHERE id = ?", (category, reel_id)
        )
        return cur.rowcount > 0
def update_summary(reel_id: int, summary: str) -> bool:
    with get_conn() as conn:
        cur = conn.execute(
            "UPDATE reels SET summary = ? WHERE id = ?", (summary, reel_id)
        )
        return cur.rowcount > 0