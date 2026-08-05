# VPN Market Research

Read-only VPN market research foundation. The first source is Reddit Data API;
Telegram, the general web, GitHub, news, and research papers can be added behind
the same orchestrator.

## Current scope

- application-only Reddit OAuth;
- searches configured VPN topics in selected subreddits;
- downloads top-level public comments for the highest-signal posts;
- does not store Reddit usernames or user IDs;
- deduplicates posts and comments in SQLite;
- expires raw Reddit content after 48 hours by default;
- never posts, votes, subscribes, messages, or modifies a Reddit account.

See [DATA_USE.md](DATA_USE.md) for the public data-use and retention statement.

## Reddit access prerequisite

Reddit currently requires explicit approval before Data API access. Request
approval for a read-only product research use case, then create a confidential
OAuth app and put its credentials in a local `.env` file.

Describe the use case accurately: monitoring public discussion about VPN
reliability, blocking, protocols, pricing, usability, and competitor products;
no posting, profiling, advertising targeting, model training, or resale of data.

## Setup

```bash
cd /Users/mikhail_99/Documents/research
python3 -m venv .venv
.venv/bin/python -m pip install -e .
cp .env.example .env
```

Fill `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET`, and the identifying
`REDDIT_USER_AGENT` in `.env`. Do not commit this file.

## Verify OAuth

```bash
.venv/bin/vpn-research verify-reddit
```

## Run collection

```bash
.venv/bin/vpn-research collect-reddit
```

Search topics and source subreddits live in `config/research.json`. Raw results
are stored in `outputs/vpn-market-research.sqlite3` and are automatically purged at
the configured retention deadline.
