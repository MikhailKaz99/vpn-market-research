"""Local configuration and secret loading."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any


def load_dotenv(path: Path) -> None:
    """Load a simple local .env file without overriding process variables."""
    if not path.is_file():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("'\""))


@dataclass(frozen=True, slots=True)
class RedditCredentials:
    client_id: str
    client_secret: str
    user_agent: str

    @classmethod
    def from_environment(cls) -> "RedditCredentials":
        values = {
            "client_id": os.environ.get("REDDIT_CLIENT_ID", "").strip(),
            "client_secret": os.environ.get("REDDIT_CLIENT_SECRET", "").strip(),
            "user_agent": os.environ.get("REDDIT_USER_AGENT", "").strip(),
        }
        missing = [name for name, value in values.items() if not value]
        if missing:
            env_names = ", ".join(f"REDDIT_{name.upper()}" for name in missing)
            raise RuntimeError(f"Missing Reddit configuration: {env_names}")
        return cls(**values)


def load_research_config(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Cannot read research config {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise RuntimeError("Research config must contain a JSON object")
    return value
