from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Iterable

from vpn_market_research.models import ResearchItem


class ResearchStore:
    def __init__(self, path: Path, raw_retention_hours: int = 48) -> None:
        self.path = path
        self.raw_retention_hours = raw_retention_hours
        path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(path)
        self.connection.execute(
            """
            CREATE TABLE IF NOT EXISTS raw_items (
                source TEXT NOT NULL,
                source_id TEXT NOT NULL,
                source_url TEXT NOT NULL,
                title TEXT NOT NULL,
                body TEXT NOT NULL,
                published_at TEXT,
                collected_at TEXT NOT NULL,
                expires_at TEXT NOT NULL,
                metadata_json TEXT NOT NULL,
                PRIMARY KEY (source, source_id)
            )
            """
        )
        self.connection.commit()

    def close(self) -> None:
        self.connection.close()

    def purge_expired(self, now: datetime | None = None) -> int:
        cutoff = (now or datetime.now(timezone.utc)).isoformat()
        cursor = self.connection.execute(
            "DELETE FROM raw_items WHERE expires_at <= ?", (cutoff,)
        )
        self.connection.commit()
        return cursor.rowcount

    def upsert(self, items: Iterable[ResearchItem]) -> int:
        expires_at = (
            datetime.now(timezone.utc) + timedelta(hours=self.raw_retention_hours)
        ).isoformat()
        rows = [
            (
                item.source,
                item.source_id,
                item.source_url,
                item.title,
                item.text,
                item.published_at,
                item.collected_at,
                expires_at,
                json.dumps(item.metadata, ensure_ascii=False, sort_keys=True),
            )
            for item in items
        ]
        if not rows:
            return 0
        self.connection.executemany(
            """
            INSERT INTO raw_items (
                source, source_id, source_url, title, body, published_at,
                collected_at, expires_at, metadata_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(source, source_id) DO UPDATE SET
                source_url = excluded.source_url,
                title = excluded.title,
                body = excluded.body,
                published_at = excluded.published_at,
                collected_at = excluded.collected_at,
                expires_at = excluded.expires_at,
                metadata_json = excluded.metadata_json
            """,
            rows,
        )
        self.connection.commit()
        return len(rows)
