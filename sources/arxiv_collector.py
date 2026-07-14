"""
ArXiv Collector - Fetches latest AI papers from ArXiv API.
Covers cs.AI, cs.CL, cs.CV, cs.LG, cs.MA categories.
"""

import asyncio
import logging
import xml.etree.ElementTree as ET
from datetime import datetime
from typing import List, Dict

import aiohttp

logger = logging.getLogger(__name__)

ARXIV_API_BASE = "http://export.arxiv.org/api/query"
ARXIV_NS = {"atom": "http://www.w3.org/2005/Atom"}


async def collect_arxiv() -> List[Dict]:
    """Collect latest AI papers from ArXiv."""
    import config

    try:
        # Build search query for multiple categories
        cat_query = " OR ".join([f"cat:{cat}" for cat in config.ARXIV_CATEGORIES])
        params = {
            "search_query": cat_query,
            "start": 0,
            "max_results": config.ARXIV_MAX_RESULTS,
            "sortBy": "submittedDate",
            "sortOrder": "descending"
        }

        async with aiohttp.ClientSession() as session:
            async with session.get(
                ARXIV_API_BASE,
                params=params,
                timeout=aiohttp.ClientTimeout(total=20)
            ) as resp:
                if resp.status != 200:
                    logger.warning(f"[ArXiv] HTTP {resp.status}")
                    return []
                content = await resp.text()

        # Parse XML response
        root = ET.fromstring(content)
        items = []

        for entry in root.findall("atom:entry", ARXIV_NS):
            title = entry.find("atom:title", ARXIV_NS)
            summary = entry.find("atom:summary", ARXIV_NS)
            published = entry.find("atom:published", ARXIV_NS)
            link = entry.find("atom:link", ARXIV_NS)

            # Get the HTML link (not API link)
            url = ""
            for lnk in entry.findall("atom:link", ARXIV_NS):
                if lnk.get("type") == "text/html":
                    url = lnk.get("href", "")
                    break
            if not url and link is not None:
                url = link.get("href", "")

            # Get categories
            categories = []
            for cat in entry.findall("atom:category", ARXIV_NS):
                term = cat.get("term", "")
                if term:
                    categories.append(term)

            pub_date = ""
            if published is not None and published.text:
                try:
                    dt = datetime.fromisoformat(published.text.replace("Z", "+00:00"))
                    pub_date = dt.strftime("%Y-%m-%d")
                except Exception:
                    pub_date = datetime.now().strftime("%Y-%m-%d")

            title_text = title.text.strip().replace("\n", " ") if title is not None and title.text else "Untitled"
            summary_text = summary.text.strip()[:500] if summary is not None and summary.text else ""

            items.append({
                "title": title_text,
                "url": url,
                "source": "ArXiv",
                "date": pub_date,
                "summary": summary_text,
                "lang": "en",
                "tags": categories[:3]  # First 3 categories as tags
            })

        logger.info(f"[ArXiv] Collected {len(items)} papers")
        return items

    except Exception as e:
        logger.error(f"[ArXiv] Error: {e}")
        return []


# Async wrapper for main.py
async def collect_arxiv_async() -> List[Dict]:
    """Async entry point for ArXiv collection."""
    return await collect_arxiv()
