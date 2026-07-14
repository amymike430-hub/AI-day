"""
RSS Feed Collector - Fetches news from multiple RSS sources.
Sources: TechCrunch AI, The Verge AI, MIT Tech Review, OpenAI Blog, Google AI Blog, 机器之心
"""

import asyncio
import logging
from datetime import datetime
from typing import List, Dict, Optional

import aiohttp
import feedparser

logger = logging.getLogger(__name__)


async def fetch_rss(session: aiohttp.ClientSession, name: str, url: str) -> List[Dict]:
    """Fetch and parse a single RSS feed."""
    try:
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=15)) as response:
            if response.status != 200:
                logger.warning(f"[RSS] {name}: HTTP {response.status}")
                return []
            content = await response.text()

        feed = feedparser.parse(content)
        items = []

        for entry in feed.entries[:10]:  # Max 10 per source
            # Parse publish date
            pub_date = None
            if hasattr(entry, "published_parsed") and entry.published_parsed:
                pub_date = datetime(*entry.published_parsed[:6]).strftime("%Y-%m-%d")
            elif hasattr(entry, "updated_parsed") and entry.updated_parsed:
                pub_date = datetime(*entry.updated_parsed[:6]).strftime("%Y-%m-%d")
            else:
                pub_date = datetime.now().strftime("%Y-%m-%d")

            # Extract summary
            summary = ""
            if hasattr(entry, "summary"):
                summary = entry.summary
            elif hasattr(entry, "description"):
                summary = entry.description

            # Clean HTML tags from summary
            if summary:
                from bs4 import BeautifulSoup
                summary = BeautifulSoup(summary, "html.parser").get_text()[:500]

            items.append({
                "title": entry.get("title", "Untitled"),
                "url": entry.get("link", ""),
                "source": name,
                "date": pub_date,
                "summary": summary.strip(),
                "lang": "zh" if name in ["机器之心"] else "en"
            })

        logger.info(f"[RSS] {name}: fetched {len(items)} items")
        return items

    except Exception as e:
        logger.error(f"[RSS] {name} error: {e}")
        return []


async def collect_all_rss() -> List[Dict]:
    """Collect news from all RSS sources concurrently."""
    import config

    async with aiohttp.ClientSession(
        headers={"User-Agent": "AI-News-Bot/1.0"}
    ) as session:
        tasks = [
            fetch_rss(session, name, url)
            for name, url in config.RSS_SOURCES.items()
        ]
        results = await asyncio.gather(*tasks, return_exceptions=True)

    all_items = []
    for result in results:
        if isinstance(result, list):
            all_items.extend(result)
        else:
            logger.error(f"[RSS] Task error: {result}")

    logger.info(f"[RSS] Total collected: {len(all_items)} items")
    return all_items
