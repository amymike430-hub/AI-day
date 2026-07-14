"""
NewsAPI Collector - Fetches AI news from NewsAPI.
Requires a free API key from https://newsapi.org
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import List, Dict

import aiohttp

logger = logging.getLogger(__name__)

NEWSAPI_BASE = "https://newsapi.org/v2/everything"


async def collect_newsapi() -> List[Dict]:
    """Collect AI news from NewsAPI."""
    import config

    if not config.NEWSAPI_KEY:
        logger.warning("[NewsAPI] No API key configured, skipping")
        return []

    try:
        # Get news from the last 24 hours
        from_date = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")

        params = {
            "q": config.NEWSAPI_QUERY,
            "from": from_date,
            "sortBy": "publishedAt",
            "language": "en",
            "pageSize": config.NEWSAPI_PAGE_SIZE,
            "apiKey": config.NEWSAPI_KEY
        }

        async with aiohttp.ClientSession() as session:
            async with session.get(
                NEWSAPI_BASE,
                params=params,
                timeout=aiohttp.ClientTimeout(total=15)
            ) as resp:
                if resp.status != 200:
                    logger.warning(f"[NewsAPI] HTTP {resp.status}")
                    return []
                data = await resp.json()

        if data.get("status") != "ok":
            logger.warning(f"[NewsAPI] API error: {data.get('message', 'Unknown')}")
            return []

        items = []
        for article in data.get("articles", []):
            if not article.get("title") or article["title"] == "[Removed]":
                continue

            pub_date = ""
            if article.get("publishedAt"):
                try:
                    pub_date = datetime.fromisoformat(
                        article["publishedAt"].replace("Z", "+00:00")
                    ).strftime("%Y-%m-%d")
                except Exception:
                    pub_date = datetime.now().strftime("%Y-%m-%d")

            summary = article.get("description", "") or ""
            if article.get("content"):
                # Use content if available, truncate
                summary = article["content"][:500]

            items.append({
                "title": article["title"],
                "url": article.get("url", ""),
                "source": article.get("source", {}).get("name", "NewsAPI"),
                "date": pub_date,
                "summary": summary,
                "lang": "en"
            })

        logger.info(f"[NewsAPI] Collected {len(items)} articles")
        return items

    except Exception as e:
        logger.error(f"[NewsAPI] Error: {e}")
        return []
