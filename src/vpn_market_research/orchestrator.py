from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from vpn_market_research.sources.reddit import RedditClient
from vpn_market_research.storage import ResearchStore


@dataclass(slots=True)
class RunSummary:
    posts_collected: int = 0
    comments_collected: int = 0
    stored: int = 0
    expired_deleted: int = 0


class ResearchOrchestrator:
    def __init__(self, reddit: RedditClient, store: ResearchStore) -> None:
        self.reddit = reddit
        self.store = store

    def run_reddit(self, config: dict[str, Any]) -> RunSummary:
        summary = RunSummary(expired_deleted=self.store.purge_expired())
        deduplicated = {}
        queries = list(config.get("queries", []))
        subreddits = list(config.get("subreddits", []))
        search_targets: list[str | None] = subreddits or [None]

        for query in queries:
            for subreddit in search_targets:
                posts = self.reddit.search_posts(
                    query,
                    subreddit=subreddit,
                    sort=str(config.get("sort", "new")),
                    time_filter=str(config.get("time_filter", "month")),
                    limit=int(config.get("posts_per_query", 25)),
                )
                for post in posts:
                    deduplicated[(post.source, post.source_id)] = post

        post_items = list(deduplicated.values())
        summary.posts_collected = len(post_items)
        comment_limit = int(config.get("comments_per_post", 15))
        post_limit = int(config.get("max_posts_with_comments", 15))
        ranked_posts = sorted(
            post_items,
            key=lambda item: int(item.metadata.get("score") or 0)
            + int(item.metadata.get("num_comments") or 0),
            reverse=True,
        )[:post_limit]
        for post in ranked_posts:
            for comment in self.reddit.top_comments(post.source_url, comment_limit):
                deduplicated[(comment.source, comment.source_id)] = comment

        summary.comments_collected = len(deduplicated) - len(post_items)
        summary.stored = self.store.upsert(deduplicated.values())
        return summary
