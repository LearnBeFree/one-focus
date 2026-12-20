import sqlite3
import time
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "focus.db"

HORIZONS = {
    "day": {"label": "ДЕНЬ", "title": "Фокус на день", "duration": 86400},
    "week": {"label": "НЕДЕЛЯ", "title": "Фокус на неделю", "duration": 604800},
    "month": {"label": "МЕСЯЦ", "title": "Фокус на месяц", "duration": 2592000},
    "year": {"label": "ГОД", "title": "Фокус на год", "duration": 31536000},
}

HORIZON_ORDER = ("day", "week", "month", "year")

VALID_STATUSES = {"active", "completed", "failed"}

_MONTHS_RU = ("янв", "фев", "мар", "апр", "мая", "июн", "июл", "авг", "сен", "окт", "ноя", "дек")

_TS_FORMAT = "%Y-%m-%d %H:%M:%S"

_COLUMNS = "id, horizon, content, status, created_at, closed_at"


def utcnow_str() -> str:
    return datetime.now(timezone.utc).strftime(_TS_FORMAT)


def parse_ts(value: str) -> float:
    return datetime.strptime(value, _TS_FORMAT).replace(tzinfo=timezone.utc).timestamp()


def format_ts_ru(value: str) -> str:
    dt = datetime.strptime(value, _TS_FORMAT)
    return f"{dt.day} {_MONTHS_RU[dt.month - 1]} {dt.year}, {dt:%H:%M}"


def human_duration(seconds: float) -> str:
    total = max(0, int(seconds))
    days, rem = divmod(total, 86400)
    hours, rem = divmod(rem, 3600)
    minutes = rem // 60
    if days:
        return f"{days} дн. {hours} ч."
    if hours:
        return f"{hours} ч. {minutes} мин."
    if minutes:
        return f"{minutes} мин."
    return f"{total} сек."


def get_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=15000")
    return conn


def init_db() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = get_db()
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS focus_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                horizon TEXT NOT NULL,
                content TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'active',
                created_at TEXT NOT NULL,
                closed_at TEXT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_focus_items_horizon_id ON focus_items (horizon, id DESC);
            CREATE INDEX IF NOT EXISTS idx_focus_items_horizon_status ON focus_items (horizon, status);
            """
        )
        conn.commit()
    finally:
        conn.close()


def get_item(item_id: int) -> dict | None:
    conn = get_db()
    try:
        row = conn.execute(
            f"SELECT {_COLUMNS} FROM focus_items WHERE id = ?", (item_id,)
        ).fetchone()
    finally:
        conn.close()
    return dict(row) if row else None


def get_latest(horizon: str) -> dict | None:
    conn = get_db()
    try:
        row = conn.execute(
            f"SELECT {_COLUMNS} FROM focus_items WHERE horizon = ? ORDER BY id DESC LIMIT 1",
            (horizon,),
        ).fetchone()
    finally:
        conn.close()
    return dict(row) if row else None


def get_items(horizon: str) -> list[dict]:
    conn = get_db()
    try:
        rows = conn.execute(
            f"SELECT {_COLUMNS} FROM focus_items WHERE horizon = ? ORDER BY id DESC",
            (horizon,),
        ).fetchall()
    finally:
        conn.close()
    items = []
    for row in rows:
        item = dict(row)
        item["created_ts"] = parse_ts(item["created_at"])
        item["closed_ts"] = parse_ts(item["closed_at"]) if item["closed_at"] else None
        item["set_at_text"] = format_ts_ru(item["created_at"])
        item["toggle_status"] = "failed" if item["status"] == "completed" else "completed"
        items.append(item)
    return items


def set_focus(horizon: str, content: str) -> None:
    now = utcnow_str()
    conn = get_db()
    try:
        with conn:
            conn.execute(
                "UPDATE focus_items SET status = 'failed', closed_at = ? WHERE horizon = ? AND status = 'active'",
                (now, horizon),
            )
            conn.execute(
                "INSERT INTO focus_items (horizon, content, status, created_at) VALUES (?, ?, 'active', ?)",
                (horizon, content, now),
            )
    finally:
        conn.close()


def update_content(item_id: int, content: str) -> None:
    conn = get_db()
    try:
        with conn:
            conn.execute("UPDATE focus_items SET content = ? WHERE id = ?", (content, item_id))
    finally:
        conn.close()


def set_status(item_id: int, status: str) -> None:
    now = utcnow_str()
    conn = get_db()
    try:
        with conn:
            if status == "active":
                conn.execute(
                    "UPDATE focus_items SET status = 'active', closed_at = NULL WHERE id = ?",
                    (item_id,),
                )
            else:
                conn.execute(
                    "UPDATE focus_items SET status = ?, closed_at = COALESCE(closed_at, ?) WHERE id = ?",
                    (status, now, item_id),
                )
    finally:
        conn.close()


def delete_item(item_id: int) -> None:
    conn = get_db()
    try:
        with conn:
            conn.execute("DELETE FROM focus_items WHERE id = ?", (item_id,))
    finally:
        conn.close()


def count_completed() -> int:
    conn = get_db()
    try:
        row = conn.execute("SELECT COUNT(*) FROM focus_items WHERE status = 'completed'").fetchone()
    finally:
        conn.close()
    return int(row[0])


def _progress(item: dict, duration: int) -> dict:
    created = item["created_ts"]
    closed = item["closed_ts"]
    now = time.time()
    if item["status"] == "completed" and closed:
        elapsed = closed - created
    else:
        elapsed = now - created
    pct = min(100.0, max(0.0, elapsed / duration * 100.0))
    remaining = duration - elapsed
    if item["status"] == "completed":
        text = f"Выполнено · в фокусе {human_duration(elapsed)}"
        color = "bg-emerald-500"
    else:
        if remaining >= 0:
            text = f"Прошло {pct:.0f}% · осталось {human_duration(remaining)}"
        else:
            text = f"Время вышло · просрочено на {human_duration(-remaining)}"
        if pct >= 80:
            color = "bg-rose-500"
        elif pct >= 50:
            color = "bg-amber-500"
        else:
            color = "bg-indigo-500"
    pulse = item["status"] == "active" and pct >= 95
    return {"pct": pct, "pct_int": round(pct), "color_class": color, "time_text": text, "pulse": pulse}


def build_card(horizon: str) -> dict:
    meta = HORIZONS[horizon]
    items = get_items(horizon)
    current = items[0] if items else None
    card = {
        "horizon": horizon,
        "label": meta["label"],
        "title": meta["title"],
        "duration": meta["duration"],
        "entries": items,
        "history_count": len(items),
        "current": current,
        "created_ts": current["created_ts"] if current else None,
        "closed_ts": current["closed_ts"] if current else None,
        "set_at_text": current["set_at_text"] if current else "",
        "pct": 0.0,
        "pct_int": 0,
        "color_class": "bg-indigo-500",
        "time_text": "",
        "pulse": False,
    }
    if current:
        card.update(_progress(current, meta["duration"]))
    return card
