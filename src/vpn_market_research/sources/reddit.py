from __future__ import annotations

import base64
import html
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from typing import Any

from vpn_market_research.config import RedditCredentials
from vpn_market_research.models import ResearchItem


TOKEN_URL = "https://www.reddit.com/api/v1/access_token"
API_BASE = "https://oauth.reddit.com"


class RedditAPIError(RuntimeError):
    pass


class RedditClient:
    """Minimal read-only Reddit OAuth client using application-only access."""

    def __init__(self, credentials: RedditCredentials, timeout: float = 20.0) -> None:
        self.credentials = credentials
        self.timeout = timeout
        self._access_token: str | None = None
        self._token_expires_at = 0.0

    def _request_json(
        self,
        url: str,
        *,
        method: str = "GET",
        data: dict[str, str] | None = None,
        authenticated: bool = True,
    ) -> Any:
        headers = {
            "Accept": "application/json",
            "User-Agent": self.credentials.user_agent,
        }
        body = None
        if data is not None:
            body = urllib.parse.urlencode(data).encode("utf-8")
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        if authenticated:
            headers["Authorization"] = f"Bearer {self.access_token()}"
        else:
            basic = base64.b64encode(
                f"{self.credentials.client_id}:{self.credentials.client_secret}".encode()
            ).decode("ascii")
            headers["Authorization"] = f"Basic {basic}"

        request = urllib.request.Request(url, data=body, headers=headers, method=method)
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                payload = response.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            error_body = exc.read().decode("utf-8", errors="replace")[:500]
            raise RedditAPIError(f"Reddit API returned HTTP {exc.code}: {error_body}") from exc
        except urllib.error.URLError as exc:
            raise RedditAPIError(f"Cannot reach Reddit API: {exc.reason}") from exc
        try:
            return json.loads(payload)
        except json.JSONDecodeError as exc:
            raise RedditAPIError("Reddit API returned invalid JSON") from exc

    def access_token(self) -> str:
        if self._access_token and time.monotonic() < self._token_expires_at:
            return self._access_token
        payload = self._request_json(
            TOKEN_URL,
            method="POST",
            data={"grant_type": "client_credentials"},
            authenticated=False,
        )
        token = payload.get("access_token") if isinstance(payload, dict) else None
        if not token:
            raise RedditAPIError("Reddit did not return an access token")
        expires_in = int(payload.get("expires_in", 3600))
        self._access_token = str(token)
        self._token_expires_at = time.monotonic() + max(60, expires_in - 60)
        return self._access_token

    def get(self, path: str, params: dict[str, str | int] | None = None) -> Any:
        query = urllib.parse.urlencode({**(params or {}), "raw_json": 1})
        return self._request_json(f"{API_BASE}{path}?{query}")

    def search_posts(
        self,
        query: str,
        *,
        subreddit: str | None = None,
        sort: str = "new",
        time_filter: str = "month",
        limit: int = 25,
    ) -> list[ResearchItem]:
        path = f"/r/{subreddit}/search" if subreddit else "/search"
        payload = self.get(
            path,
            {
                "q": query,
                "restrict_sr": "on" if subreddit else "off",
                "sort": sort,
                "t": time_filter,
                "type": "link",
                "limit": min(max(limit, 1), 100),
            },
        )
        children = payload.get("data", {}).get("children", [])
        items: list[ResearchItem] = []
        for child in children:
            data = child.get("data", {})
            reddit_id = str(data.get("id", "")).strip()
            permalink = str(data.get("permalink", "")).strip()
            if not reddit_id or not permalink:
                continue
            created = data.get("created_utc")
            published_at = None
            if isinstance(created, (int, float)):
                published_at = datetime.fromtimestamp(created, timezone.utc).isoformat()
            items.append(
                ResearchItem(
                    source="reddit",
                    source_id=f"post:{reddit_id}",
                    source_url="https://www.reddit.com" + permalink,
                    title=html.unescape(str(data.get("title", ""))).strip(),
                    text=html.unescape(str(data.get("selftext", ""))).strip(),
                    published_at=published_at,
                    metadata={
                        "subreddit": data.get("subreddit"),
                        "score": data.get("score"),
                        "upvote_ratio": data.get("upvote_ratio"),
                        "num_comments": data.get("num_comments"),
                        "query": query,
                    },
                )
            )
        return items

    def top_comments(self, source_url: str, limit: int = 15) -> list[ResearchItem]:
        parsed = urllib.parse.urlparse(source_url)
        path = parsed.path.rstrip("/") + ".json"
        payload = self.get(path, {"sort": "top", "limit": min(max(limit, 1), 100), "depth": 1})
        if not isinstance(payload, list) or len(payload) < 2:
            return []
        children = payload[1].get("data", {}).get("children", [])
        items: list[ResearchItem] = []
        for child in children:
            data = child.get("data", {})
            comment_id = str(data.get("id", "")).strip()
            body = html.unescape(str(data.get("body", ""))).strip()
            permalink = str(data.get("permalink", "")).strip()
            if not comment_id or not body or not permalink:
                continue
            created = data.get("created_utc")
            published_at = None
            if isinstance(created, (int, float)):
                published_at = datetime.fromtimestamp(created, timezone.utc).isoformat()
            items.append(
                ResearchItem(
                    source="reddit",
                    source_id=f"comment:{comment_id}",
                    source_url="https://www.reddit.com" + permalink,
                    title="Reddit comment",
                    text=body,
                    published_at=published_at,
                    metadata={
                        "subreddit": data.get("subreddit"),
                        "score": data.get("score"),
                        "parent_post_url": source_url,
                    },
                )
            )
        return items
