"""
Summarizer Module - Extracts and cleans summary text from news items.
Generates concise Chinese summaries from raw content.
"""

import logging
import re
from typing import List, Dict

logger = logging.getLogger(__name__)


def clean_summary(text: str, max_length: int = 300) -> str:
    """Clean and truncate summary text."""
    if not text:
        return ""

    # Remove HTML tags
    text = re.sub(r'<[^>]+>', '', text)

    # Remove URLs
    text = re.sub(r'https?://\S+', '', text)

    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text).strip()

    # Remove common prefixes
    for prefix in ["摘要：", "摘要:", "Summary:", "Abstract:", "简介："]:
        if text.startswith(prefix):
            text = text[len(prefix):].strip()

    # Truncate to max length
    if len(text) > max_length:
        # Try to cut at sentence boundary
        cut_pos = text[:max_length].rfind('。')
        if cut_pos == -1:
            cut_pos = text[:max_length].rfind('. ')
        if cut_pos == -1:
            cut_pos = text[:max_length].rfind('，')
        if cut_pos == -1:
            cut_pos = max_length

        text = text[:cut_pos].rstrip() + "..."

    return text


def generate_summary(item: Dict) -> str:
    """Generate a clean summary for a news item."""
    import config

    # Use existing summary if available
    summary = item.get("summary", "")

    if not summary:
        # Generate a basic summary from available info
        title = item.get("title", "")
        source = item.get("source", "")
        date = item.get("date", "")
        summary = f"来自{source}的报道，发布于{date}。"

    # Clean and truncate
    return clean_summary(summary, config.SUMMARY_MAX_LENGTH)


def process_summaries(items: List[Dict]) -> List[Dict]:
    """Process and clean summaries for all news items."""
    for item in items:
        item["summary"] = generate_summary(item)

    logger.info(f"[Summarizer] Processed {len(items)} summaries")
    return items
