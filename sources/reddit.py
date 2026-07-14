"""
Reddit Collector - Fetches AI-related posts from Reddit subreddits.
Uses Reddit's public JSON API (no authentication required).
"""

import asyncio
import logging
from datetime import datetime
from typing import List, Dict

import aiohttp

logger = logging.getLogger(__name__)


async def _fetch_subreddit(session: aiohttp.ClientSession, subreddit: str, limit: int = 15) -> List[Dict]:
    """Fetch top posts from a single subreddit."""
    try:
        url = f"https://www.reddit.com/r/{subreddit}/hot.json?limit={limit}"
        headers = {"User-Agent": "AI-News-Bot/1.0"}

        async with session.get(url, headers=headers, timeout=aiohttp.ClientTimeout(total=15)) as resp:
            if resp.status != 200:
                logger.warning(f"[Reddit] r/{subreddit}: HTTP {resp.status}")
                return []
            data = await resp.json()

        items = []
        for post in data.get("data", {}).get("children", []):
            pdata = post.get("data", {})
            if pdata.get("stickied"):
                continue  # Skip stickied posts

            pub_date = datetime.fromtimestamp(pdata.get("created_utc", 0)).strftime("%Y-%m-%d")
            selftext = pdata.get("selftext", "")[:500]

            items.append({
                "title": pdata.get("title", "Untitled"),
                "url": f"https://www.reddit.com{pdata.get('permalink', '')}",
                "source": f"Reddit r/{subreddit}",
                "date": pub_date,
                "summary": selftext if selftext else f"Score: {pdata.get('score', 0)} | Comments: {pdata.get('num_comments', 0)}",
                "lang": "en"
            })

        logger.info(f"[Reddit] r/{subreddit}: fetched {len(items)} items")
        return items

    except Exception as e:
        logger.error(f"[Reddit] r/{subreddit} error: {e}")
        return []


async def collect_reddit() -> List[Dict]:
    """Collect posts from all configured subreddits."""
    import config

    async with aiohttp.ClientSession() as session:
        tasks = [
            _fetch_subreddit(session, sub, config.REDDIT_POST_LIMIT)
            for sub in config.REDDIT_SUBREDDITS
        ]
        results = await asyncio.gather(*tasks, return_exceptions=True)

    all_items = []
    for result in results:
        if isinstance(result, list):
            all_items.extend(result)

    logger.info(f"[Reddit] Total collected: {len(all_items)} items")
    return all_items
