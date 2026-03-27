"""
Reddit Content Organizer
========================
Aggregates public Reddit posts from configured subreddits into a
structured feed for manual review. Read-only -- never posts, votes,
or comments.

Usage:
    python main.py
    python main.py --output feeds/latest.json
    python main.py --keyword "python" --limit 50
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import praw
import yaml
from dotenv import load_dotenv

load_dotenv()

DEFAULT_CONFIG = "config.yaml"
DEFAULT_LIMIT = 25


def load_config(path: str) -> dict:
    with open(path) as f:
        return yaml.safe_load(f)


def build_client() -> praw.Reddit:
    required = ["REDDIT_CLIENT_ID", "REDDIT_CLIENT_SECRET", "REDDIT_USER_AGENT"]
    missing = [k for k in required if not os.environ.get(k)]
    if missing:
        print(f"Error: missing environment variables: {', '.join(missing)}")
        print("Copy .env.example to .env and fill in your credentials.")
        sys.exit(1)

    return praw.Reddit(
        client_id=os.environ["REDDIT_CLIENT_ID"],
        client_secret=os.environ["REDDIT_CLIENT_SECRET"],
        user_agent=os.environ["REDDIT_USER_AGENT"],
        username=os.environ.get("REDDIT_USERNAME", ""),
        password=os.environ.get("REDDIT_PASSWORD", ""),
    )


def fetch_posts(
    reddit: praw.Reddit,
    subreddit_name: str,
    *,
    limit: int = DEFAULT_LIMIT,
    min_score: int = 1,
    max_age_hours: int = 48,
    keywords: list[str] | None = None,
) -> list[dict]:
    now = time.time()
    cutoff = now - (max_age_hours * 3600)
    posts = []

    try:
        subreddit = reddit.subreddit(subreddit_name)
        for submission in subreddit.new(limit=limit):
            if submission.created_utc < cutoff:
                continue
            if submission.score < min_score:
                continue
            if keywords:
                text = f"{submission.title} {submission.selftext}".lower()
                if not any(kw.lower() in text for kw in keywords):
                    continue

            posts.append({
                "id": submission.id,
                "subreddit": subreddit_name,
                "title": submission.title,
                "author": str(submission.author) if submission.author else "[deleted]",
                "score": submission.score,
                "url": f"https://reddit.com{submission.permalink}",
                "created_utc": datetime.fromtimestamp(
                    submission.created_utc, tz=timezone.utc
                ).isoformat(),
                "flair": submission.link_flair_text or "",
                "preview": (submission.selftext[:300] + "...") if len(submission.selftext) > 300 else submission.selftext,
            })
    except Exception as exc:
        print(f"  Warning: could not fetch r/{subreddit_name}: {exc}")

    return posts


def display_posts(all_posts: list[dict]) -> None:
    if not all_posts:
        print("No posts matched your filters.")
        return

    for post in all_posts:
        print(f"\n{'=' * 60}")
        print(f"r/{post['subreddit']}  |  {post['flair'] or 'no flair'}  |  score: {post['score']}")
        print(f"{post['title']}")
        print(f"by u/{post['author']}  |  {post['created_utc']}")
        if post["preview"]:
            print(f"\n  {post['preview']}")
        print(f"\n  {post['url']}")

    print(f"\n{'=' * 60}")
    print(f"Total: {len(all_posts)} posts")


def save_posts(all_posts: list[dict], output_path: str) -> None:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        json.dump(all_posts, f, indent=2, ensure_ascii=False)
    print(f"Saved {len(all_posts)} posts to {path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Aggregate Reddit posts from configured subreddits")
    parser.add_argument("--config", default=DEFAULT_CONFIG, help="Path to config YAML")
    parser.add_argument("--output", "-o", help="Save results to JSON file instead of printing")
    parser.add_argument("--keyword", "-k", help="Filter posts by keyword")
    parser.add_argument("--limit", "-l", type=int, default=DEFAULT_LIMIT, help="Max posts per subreddit")
    args = parser.parse_args()

    config = load_config(args.config)
    reddit = build_client()

    subreddits = config.get("subreddits", [])
    filters = config.get("filters", {})
    min_score = filters.get("min_score", 1)
    max_age_hours = filters.get("max_age_hours", 48)
    keywords = filters.get("keywords", [])
    if args.keyword:
        keywords = [args.keyword]

    all_posts = []
    for sub in subreddits:
        print(f"Fetching r/{sub}...")
        posts = fetch_posts(
            reddit,
            sub,
            limit=args.limit,
            min_score=min_score,
            max_age_hours=max_age_hours,
            keywords=keywords or None,
        )
        all_posts.extend(posts)
        print(f"  Found {len(posts)} posts")

    all_posts.sort(key=lambda p: p["created_utc"], reverse=True)

    if args.output:
        save_posts(all_posts, args.output)
    else:
        display_posts(all_posts)


if __name__ == "__main__":
    main()
