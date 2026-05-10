import sqlite3
from datetime import datetime, date, timedelta
from pathlib import Path
from dataclasses import dataclass
from typing import Optional

from config import APP_DIR

DB_PATH = APP_DIR / "usage.db"

PRICING_PER_TOKEN_CNY = {
    "input_cache_hit": 0.028 / 1_000_000,
    "input_cache_miss": 0.28 / 1_000_000,
    "output": 0.42 / 1_000_000,
}


@dataclass
class BalanceSnapshot:
    id: Optional[int]
    timestamp: str
    currency: str
    total_balance: float
    granted_balance: float
    topped_up_balance: float


@dataclass
class DailyUsage:
    date: str
    currency: str
    balance_start: float
    balance_end: float
    cost: float
    estimated_tokens: float


def _get_conn() -> sqlite3.Connection:
    APP_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = _get_conn()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS balance_snapshots (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            currency TEXT NOT NULL,
            total_balance REAL NOT NULL,
            granted_balance REAL NOT NULL,
            topped_up_balance REAL NOT NULL
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_snapshots_ts
        ON balance_snapshots(timestamp)
    """)
    conn.commit()
    conn.close()


def record_snapshot(currency: str, total_balance: float,
                    granted_balance: float, topped_up_balance: float) -> None:
    now = datetime.now().isoformat()
    conn = _get_conn()
    conn.execute(
        "INSERT INTO balance_snapshots (timestamp, currency, total_balance, granted_balance, topped_up_balance) "
        "VALUES (?, ?, ?, ?, ?)",
        (now, currency, total_balance, granted_balance, topped_up_balance),
    )
    conn.commit()
    conn.close()


def get_latest_snapshot(currency: str = "CNY") -> Optional[BalanceSnapshot]:
    conn = _get_conn()
    row = conn.execute(
        "SELECT * FROM balance_snapshots WHERE currency = ? ORDER BY timestamp DESC LIMIT 1",
        (currency,),
    ).fetchone()
    conn.close()
    if not row:
        return None
    return BalanceSnapshot(
        id=row["id"],
        timestamp=row["timestamp"],
        currency=row["currency"],
        total_balance=row["total_balance"],
        granted_balance=row["granted_balance"],
        topped_up_balance=row["topped_up_balance"],
    )


def get_snapshots_since(since: str, currency: str = "CNY") -> list[BalanceSnapshot]:
    conn = _get_conn()
    rows = conn.execute(
        "SELECT * FROM balance_snapshots WHERE currency = ? AND timestamp >= ? ORDER BY timestamp ASC",
        (currency, since),
    ).fetchall()
    conn.close()
    return [
        BalanceSnapshot(
            id=r["id"],
            timestamp=r["timestamp"],
            currency=r["currency"],
            total_balance=r["total_balance"],
            granted_balance=r["granted_balance"],
            topped_up_balance=r["topped_up_balance"],
        )
        for r in rows
    ]


def get_daily_usage(days: int = 7, currency: str = "CNY") -> list[DailyUsage]:
    today = date.today()
    result = []
    conn = _get_conn()

    for i in range(days):
        target = today - timedelta(days=i)
        day_start = datetime(target.year, target.month, target.day).isoformat()
        day_end = datetime(target.year, target.month, target.day, 23, 59, 59).isoformat()

        first_row = conn.execute(
            "SELECT total_balance FROM balance_snapshots WHERE currency = ? AND timestamp >= ? AND timestamp <= ? ORDER BY timestamp ASC LIMIT 1",
            (currency, day_start, day_end),
        ).fetchone()

        last_row = conn.execute(
            "SELECT total_balance FROM balance_snapshots WHERE currency = ? AND timestamp >= ? AND timestamp <= ? ORDER BY timestamp DESC LIMIT 1",
            (currency, day_start, day_end),
        ).fetchone()

        if first_row and last_row:
            bal_start = first_row["total_balance"]
            bal_end = last_row["total_balance"]
            cost = max(0, bal_start - bal_end)
            avg_price = (PRICING_PER_TOKEN_CNY["input_cache_miss"] + PRICING_PER_TOKEN_CNY["output"]) / 2
            est_tokens = cost / avg_price if avg_price > 0 else 0
            result.append(DailyUsage(
                date=target.isoformat(),
                currency=currency,
                balance_start=bal_start,
                balance_end=bal_end,
                cost=cost,
                estimated_tokens=est_tokens,
            ))

    conn.close()
    result.reverse()
    return result


def get_today_usage(currency: str = "CNY") -> Optional[DailyUsage]:
    usages = get_daily_usage(days=1, currency=currency)
    return usages[0] if usages else None
