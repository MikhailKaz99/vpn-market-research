from __future__ import annotations

import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from vpn_market_research.models import ResearchItem
from vpn_market_research.storage import ResearchStore


class ResearchStoreTest(unittest.TestCase):
    def test_upsert_and_expiry(self):
        with tempfile.TemporaryDirectory() as directory:
            store = ResearchStore(Path(directory) / "test.sqlite3", raw_retention_hours=1)
            try:
                stored = store.upsert(
                    [ResearchItem("reddit", "post:1", "https://example.com", "Title", "Body", None)]
                )
                self.assertEqual(stored, 1)
                deleted = store.purge_expired(datetime.now(timezone.utc) + timedelta(hours=2))
                self.assertEqual(deleted, 1)
            finally:
                store.close()


if __name__ == "__main__":
    unittest.main()
