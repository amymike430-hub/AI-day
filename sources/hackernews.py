"""
Hacker News Collector - Fetches AI-related stories from Hacker News API.
Uses the official Firebase API (no authentication required).
"""

import asyncio
import logging
from datetime import datetime
from typing import List, Dict

import aiohttp

logger = logging.getLogger(__name__)

HN_API_BASE = "https://hacker-news.firebaseio.com/v0"


def _is_ai_related(title: str, keywords: list) -> bool:
    """Check if a story title is AI-related."""
    title_lower = title.lower()
    return any(kw in title_lower for kw in keywords)


async def _fetch_story(session: aiohttp.ClientSession, story_id: int) -> Optional[Dict]:
    """Fetch a single story by ID."""
    try:
        url = f"{HN_API_BASE}/item/{story_id}.json"
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as resp:
            if resp.status != 200:
                return None
            data = await resp.json()
            if not data or data.get("type") != "story":
                return None
            return data
    except Exception:
        return None


async def collect_hackernews() -> List[Dict]:
    """Collect AI-related stories from Hacker News."""
    import config

    try:
        async with aiohttp.ClientSession() as session:
            # Get top story IDs
            async with session.get(
                f"{HN_API_BASE}/topstories.json",
                timeout=aiohttp.ClientTimeout(total=10)
            ) as resp:
                if resp.status != 200:
                    logger.warning(f"[HN] Failed to fetch top stories: HTTP {resp.status}")
                    return []
                story_ids = await resp.json()

            # Fetch top stories (limit to top 50 for filtering)
            story_ids = story_ids[:50]
            tasks = [_fetch_story(session, sid) for sid in story_ids]
            stories = await asyncio.gather(*tasks, return_exceptions=True)

        # Filter AI-related stories
        ai_stories = []
        for story in stories:
            if isinstance(story, dict) and story.get("title"):
                if _is_ai_related(story["title"], config.HN_AI_KEYWORDS):
                    pub_date = datetime.fromtimestamp(story.get("time", 0)).strftime("%Y-%m-%d")
                    ai_stories.append({
                        "title": story["title"],
                        "url": story.get("url", f"https://news.ycombinator.com/item?id={story['id']}"),
                        "source": "Hacker News",
                        "date": pub_date,
                        "summary": f"HN Score: {story.get('score', 0)} | Comments: {story.get('descendants', 0)}",
                        "lang": "en"
                    })

        # Limit to configured count
        ai_stories = ai_stories[:config.HN_TOP_STORIES_COUNT]
        logger.info(f"[HN] Collected {len(ai_stories)} AI-related stories")
        return ai_stories

    except Exception as e:
        logger.error(f"[HN] Error: {e}")
        return []
