"""
Categorizer Module - Classifies news items into AI topic categories.
Uses keyword matching with scoring to assign primary and secondary categories.
"""

import logging
import re
from typing import List, Dict, Tuple
from collections import defaultdict

logger = logging.getLogger(__name__)


def _calculate_category_score(text: str, keywords: List[str]) -> int:
    """Calculate how well a text matches a category's keywords."""
    text_lower = text.lower()
    score = 0

    for keyword in keywords:
        keyword_lower = keyword.lower()
        # Count occurrences
        count = text_lower.count(keyword_lower)
        if count > 0:
            # Weight: longer keywords get higher weight
            weight = max(1, len(keyword) // 3)
            score += count * weight

    return score


def categorize_item(item: Dict, categories: Dict) -> List[str]:
    """
    Categorize a single news item.
    Returns a list of category keys (primary first).
    """
    import config

    # Combine title and summary for matching
    text = f"{item.get('title', '')} {item.get('summary', '')}"

    if not text.strip():
        return ["Industry"]  # Default category

    # Calculate scores for each category
    scores: List[Tuple[str, int]] = []
    for cat_key, cat_info in categories.items():
        score = _calculate_category_score(text, cat_info["keywords"])
        if score > 0:
            scores.append((cat_key, score))

    # Sort by score descending
    scores.sort(key=lambda x: x[1], reverse=True)

    if not scores:
        return ["Industry"]  # Default if no match

    # Return top categories (primary + secondary if score is close)
    result = [scores[0][0]]

    # Add secondary category if score is at least 50% of primary
    if len(scores) > 1 and scores[1][1] >= scores[0][1] * 0.5:
        result.append(scores[1][0])

    return result


def categorize_all(items: List[Dict]) -> List[Dict]:
    """
    Categorize all news items.
    Each item gets 'categories' field with list of category keys.
    """
    import config

    category_stats = defaultdict(int)

    for item in items:
        categories = categorize_item(item, config.CATEGORIES)
        item["categories"] = categories

        for cat in categories:
            category_stats[cat] += 1

    # Log statistics
    for cat, count in sorted(category_stats.items(), key=lambda x: x[1], reverse=True):
        cat_name = config.CATEGORIES.get(cat, {}).get("name", cat)
        logger.info(f"[Categorizer] {cat_name}: {count} items")

    logger.info(f"[Categorizer] Total categorized: {len(items)} items")
    return items
