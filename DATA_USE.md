# Data use and privacy

This project is a read-only client for aggregated analysis of public discussions
about VPN reliability, network restrictions, protocols, pricing, and usability.

## Data accessed

- Public Reddit posts returned by narrowly scoped searches.
- Public top-level comments on a limited number of relevant posts.
- Public metadata such as subreddit, publication time, score, and comment count.

The collector does not intentionally store Reddit usernames, user IDs, profile
URLs, avatars, flair, private messages, private communities, or account data.

## Retention and outputs

Raw post and comment content is stored locally for no more than 48 hours and is
then deleted automatically. Longer-lived outputs are limited to aggregated
themes, counts, product observations, and source URLs.

Reddit data is not sold, used for advertising targeting, used to profile
individual users, or used to train machine-learning models.

## Actions not performed

The application does not post, comment, vote, message, subscribe, moderate, or
contact Reddit users. It uses application-only OAuth with read-only endpoints
and respects Reddit rate limits.

