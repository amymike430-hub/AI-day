"""
Chinese Sources Collector - Fetches news from Chinese AI media.
Sources: 机器之心 (RSS), 量子位 (web scraping)
"""

import asyncio
import logging
from datetime import datetime
from typing import List, Dict

import aiohttp
import feedparser
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)


async def _fetch_jiqizhixin(session: aiohttp.ClientSession) -> List[Dict]:
    """Fetch from 机器之心 RSS feed."""
    try:
        url = "https://www.jiqizhixin.com/rss"
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=15)) as resp:
            if resp.status != 200:
                logger.warning(f"[机器之心] HTTP {resp.status}")
                return []
            content = await resp.text()

        feed = feedparser.parse(content)
        items = []

        for entry in feed.entries[:10]:
            pub_date = ""
            if hasattr(entry, "published_parsed") and entry.published_parsed:
                pub_date = datetime(*entry.published_parsed[:6]).strftime("%Y-%m-%d")
            else:
                pub_date = datetime.now().strftime("%Y-%m-%d")

            summary = ""
            if hasattr(entry, "summary"):
                summary = BeautifulSoup(entry.summary, "html.parser").get_text()[:500]

            items.append({
                "title": entry.get("title", "Untitled"),
                "url": entry.get("link", ""),
                "source": "机器之心",
                "date": pub_date,
                "summary": summary.strip(),
                "lang": "zh"
            })

        logger.info(f"[机器之心] Fetched {len(items)} items")
        return items

    except Exception as e:
        logger.error(f"[机器之心] Error: {e}")
        return []


async def _fetch_qbitai(session: aiohttp.ClientSession) -> List[Dict]:
    """Fetch from 量子位 website (scraping)."""
    try:
        url = "https://www.qbitai.com/"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }

        async with session.get(url, headers=headers, timeout=aiohttp.ClientTimeout(total=15)) as resp:
            if resp.status != 200:
                logger.warning(f"[量子位] HTTP {resp.status}")
                return []
            content = await resp.text()

        soup = BeautifulSoup(content, "html.parser")
        items = []

        # Find article links - common patterns for Chinese tech blogs
        articles = soup.find_all("article") or soup.find_all("div", class_=lambda x: x and ("post" in x.lower() or "article" in x.lower() or "news" in x.lower()))

        if not articles:
            # Fallback: find all links with article-like patterns
            articles = soup.find_all("a", href=True)

        for article in articles[:10]:
            try:
                # Try to extract title and link
                if article.name == "a":
                    title = article.get_text(strip=True)
                    link = article.get("href", "")
                else:
                    a_tag = article.find("a", href=True)
                    if not a_tag:
                        continue
                    title = a_tag.get_text(strip=True)
                    link = a_tag.get("href", "")

                if not title or len(title) < 5:
                    continue

                # Make absolute URL
                if link and not link.startswith("http"):
                    link = f"https://www.qbitai.com{link}"

                # Extract date from article if possible
                date_elem = article.find("time") or article.find("span", class_=lambda x: x and "date" in x.lower() if x else False)
                pub_date = datetime.now().strftime("%Y-%m-%d")
                if date_elem:
                    date_text = date_elem.get_text(strip=True)
                    # Try to parse various date formats
                    for fmt in ["%Y-%m-%d", "%Y/%m/%d", "%m月%d日"]:
                        try:
                            pub_date = datetime.strptime(date_text, fmt).strftime("%Y-%m-%d")
                            break
                        except ValueError:
                            continue

                items.append({
                    "title": title,
                    "url": link,
                    "source": "量子位",
                    "date": pub_date,
                    "summary": "",
                    "lang": "zh"
                })

            except Exception:
                continue

        logger.info(f"[量子位] Fetched {len(items)} items")
        return items

    except Exception as e:
        logger.error(f"[量子位] Error: {e}")
        return []


async def collect_chinese_sources() -> List[Dict]:
    """Collect news from all Chinese sources."""
    async with aiohttp.ClientSession(
        headers={"User-Agent": "AI-News-Bot/1.0"}
    ) as session:
        results = await asyncio.gather(
            _fetch_jiqizhixin(session),
            _fetch_qbitai(session),
            return_exceptions=True
        )

    all_items = []
    for result in results:
        if isinstance(result, list):
            all_items.extend(result)

    logger.info(f"[Chinese] Total collected: {len(all_items)} items")
    return all_items
