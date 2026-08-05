from __future__ import annotations

import unittest

from vpn_market_research.config import RedditCredentials
from vpn_market_research.sources.reddit import RedditClient


class StubRedditClient(RedditClient):
    def get(self, path, params=None):
        if path.endswith(".json"):
            return [
                {},
                {
                    "data": {
                        "children": [
                            {
                                "data": {
                                    "id": "comment1",
                                    "body": "Works on mobile networks.",
                                    "permalink": "/r/VPN/comments/post1/x/comment1/",
                                    "created_utc": 1_700_000_100,
                                    "subreddit": "VPN",
                                    "score": 9,
                                }
                            }
                        ]
                    }
                },
            ]
        return {
            "data": {
                "children": [
                    {
                        "data": {
                            "id": "post1",
                            "title": "VPN blocked",
                            "selftext": "Need a reliable protocol",
                            "permalink": "/r/VPN/comments/post1/vpn_blocked/",
                            "created_utc": 1_700_000_000,
                            "subreddit": "VPN",
                            "score": 12,
                            "upvote_ratio": 0.9,
                            "num_comments": 4,
                        }
                    }
                ]
            }
        }


class RedditClientTest(unittest.TestCase):
    def setUp(self):
        credentials = RedditCredentials("id", "secret", "test-agent/0.1")
        self.client = StubRedditClient(credentials)

    def test_search_normalizes_post_without_author_identity(self):
        item = self.client.search_posts("VPN", subreddit="VPN")[0]
        self.assertEqual(item.source_id, "post:post1")
        self.assertEqual(item.metadata["subreddit"], "VPN")
        self.assertNotIn("author", item.metadata)

    def test_top_comments_normalizes_comment(self):
        item = self.client.top_comments(
            "https://www.reddit.com/r/VPN/comments/post1/vpn_blocked/"
        )[0]
        self.assertEqual(item.source_id, "comment:comment1")
        self.assertEqual(item.metadata["score"], 9)


if __name__ == "__main__":
    unittest.main()
