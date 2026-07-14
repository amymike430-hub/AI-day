"""
Deduplicator Module - Removes duplicate news items based on title similarity.
Uses SequenceMatcher for fuzzy string matching.
"""

import json
import logging
from pathlib import Path
from typing import List, Dict, Set
from difflib import SequenceMatcher

logger = logging.getLogger(__name__)


def _similarity(a: str, b: str) -> float:
    """Calculate similarity ratio between two strings."""
    # Normalize: lowercase, remove extra spaces
    a_norm = " ".join(a.lower().split())
    b_norm = " ".join(b.lower().split())
    return SequenceMatcher(None, a_norm, b_norm).ratio()


def _load_history(history_file: Path) -> Set[str]:
    """Load previously seen titles from history file."""
    try:
        if history_file.exists():
            with open(history_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                return set(data.get("seen_titles", []))
    except Exception as e:
        logger.warning(f"[Dedup] Failed to load history: {e}")
    return set()


def _save_history(history_file: Path, titles: Set[str]):
    """Save seen titles to history file."""
    try:
        # Keep only last 1000 titles to prevent file from growing too large
        title_list = list(titles)[-1000:]
        with open(history_file, "w", encoding="utf-8") as f:
            json.dump({"seen_titles": title_list}, f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.warning(f"[Dedup] Failed to save history: {e}")


def deduplicate(items: List[Dict], history_file: Path = None) -> List[Dict]:
    """
    Remove duplicate news items.
    1. Remove items seen in previous runs (from history)
    2. Remove items with similar titles within this batch
    """
    import config

    if history_file is None:
        history_file = config.HISTORY_FILE

    threshold = config.DEDUP_THRESHOLD

    # Load history
    seen_titles = _load_history(history_file)
    initial_count = len(items)

    unique_items = []
    current_titles = []  # Titles from this batch

    for item in items:
        title = item.get("title", "").strip()
        if not title:
            continue

        # Check against history
        is_dup_history = False
        for seen in seen_titles:
            if _similarity(title, seen) > threshold:
                is_dup_history = True
                break

        if is_dup_history:
            continue

        # Check against current batch
        is_dup_batch = False
        for current in current_titles:
            if _similarity(title, current) > threshold:
                is_dup_batch = True
                break

        if is_dup_batch:
            continue

        # Unique item
        unique_items.append(item)
        current_titles.append(title)

    # Update history with new titles
    new_titles = {item.get("title", "").strip() for item in unique_items if item.get("title")}
    seen_titles.update(new_titles)
    _save_history(history_file, seen_titles)

    removed = initial_count - len(unique_items)
    logger.info(f"[Dedup] Removed {removed} duplicates, {len(unique_items)} unique items remaining")

    return unique_items
