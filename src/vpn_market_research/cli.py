from __future__ import annotations

import argparse
import json
import os
from dataclasses import asdict
from pathlib import Path

from vpn_market_research.config import RedditCredentials, load_dotenv, load_research_config
from vpn_market_research.orchestrator import ResearchOrchestrator
from vpn_market_research.sources.reddit import RedditClient
from vpn_market_research.storage import ResearchStore


def main() -> None:
    parser = argparse.ArgumentParser(description="Read-only VPN research orchestrator")
    parser.add_argument("command", choices=["verify-reddit", "collect-reddit"])
    parser.add_argument("--env", type=Path, default=Path(".env"))
    args = parser.parse_args()

    load_dotenv(args.env)
    config_path = Path(os.environ.get("VPN_RESEARCH_CONFIG", "config/research.json"))
    database_path = Path(
        os.environ.get("VPN_RESEARCH_DB", "outputs/vpn-market-research.sqlite3")
    )
    credentials = RedditCredentials.from_environment()
    client = RedditClient(credentials)

    if args.command == "verify-reddit":
        client.access_token()
        print(json.dumps({"authorized": True, "mode": "application-only", "scope": "public read"}))
        return

    config = load_research_config(config_path)
    reddit_config = config.get("reddit", {})
    if not reddit_config.get("enabled", False):
        raise RuntimeError("Reddit collector is disabled in the research config")
    store = ResearchStore(
        database_path,
        raw_retention_hours=int(config.get("storage", {}).get("raw_retention_hours", 48)),
    )
    try:
        summary = ResearchOrchestrator(client, store).run_reddit(reddit_config)
        print(json.dumps(asdict(summary), ensure_ascii=False, indent=2))
    finally:
        store.close()


if __name__ == "__main__":
    main()
