"""
Markdown Generator Module - Generates categorized Markdown files from news items.
Creates daily news files organized by AI topic categories.
"""

import logging
from datetime import datetime
from pathlib import Path
from typing import List, Dict
from collections import defaultdict

logger = logging.getLogger(__name__)


def _generate_item_md(index: int, item: Dict, category_name: str) -> str:
    """Generate Markdown for a single news item."""
    title = item.get("title", "Untitled")
    url = item.get("url", "")
    source = item.get("source", "Unknown")
    date = item.get("date", "Unknown")
    summary = item.get("summary", "暂无摘要")

    # Generate tags
    tags = item.get("tags", [])
    categories = item.get("categories", [])
    tag_str = " ".join([f"`#{t}`" for t in tags]) if tags else ""
    if categories:
        tag_str += " " + " ".join([f"`#{c}`" for c in categories])

    # Build item markdown
    lines = [
        f"## {index}. {title}",
        "",
        "| 字段 | 内容 |",
        "|------|------|",
        f"| **发布时间** | {date} |",
        f"| **来源** | {source} |",
        f"| **原文链接** | [{url}]({url}) |",
    ]

    if tag_str.strip():
        lines.append(f"| **标签** | {tag_str.strip()} |")

    lines.extend([
        "",
        f"**摘要：** {summary}",
        "",
        "---",
        ""
    ])

    return "\n".join(lines)


def generate_category_md(category_key: str, category_info: Dict, items: List[Dict], today: str) -> str:
    """Generate complete Markdown file for a category."""
    emoji = category_info["emoji"]
    name = category_info["name"]

    header = f"""# {emoji} {name} ({category_key})

> 自动采集于 {today} | 共 {len(items)} 条

---

"""
    body = ""
    for idx, item in enumerate(items, 1):
        body += _generate_item_md(idx, item, name)

    return header + body


def generate_index_md(today: str, category_stats: Dict[str, int], total: int) -> str:
    """Generate an index/overview Markdown file."""
    lines = [
        f"# 📰 AI 每日新闻 - {today}",
        "",
        f"> 自动生成 | 共 {total} 条新闻",
        "",
        "## 📊 分类统计",
        "",
        "| 分类 | 数量 |",
        "|------|------|",
    ]

    import config
    for cat_key, count in sorted(category_stats.items(), key=lambda x: x[1], reverse=True):
        cat_name = config.CATEGORIES.get(cat_key, {}).get("name", cat_key)
        emoji = config.CATEGORIES.get(cat_key, {}).get("emoji", "")
        if count > 0:
            lines.append(f"| {emoji} [{cat_name}](./{cat_key}.md) | {count} |")

    lines.extend([
        "",
        "---",
        "",
        f"*更新时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*",
        ""
    ])

    return "\n".join(lines)


def generate_markdown_files(items: List[Dict]) -> Dict[str, int]:
    """
    Generate all Markdown files for today's news.
    Returns statistics about generated files.
    """
    import config

    today = datetime.now().strftime("%Y-%m-%d")
    output_dir = config.OUTPUT_DIR / today
    output_dir.mkdir(parents=True, exist_ok=True)

    # Group items by category
    categorized = defaultdict(list)
    for item in items:
        for cat in item.get("categories", ["Industry"]):
            categorized[cat].append(item)

    # Generate category files
    category_stats = {}
    for cat_key, cat_info in config.CATEGORIES.items():
        cat_items = categorized.get(cat_key, [])
        if not cat_items:
            category_stats[cat_key] = 0
            continue

        # Sort by date (newest first)
        cat_items.sort(key=lambda x: x.get("date", ""), reverse=True)

        # Limit items per category
        cat_items = cat_items[:config.MAX_ITEMS_PER_CATEGORY]

        # Generate markdown
        content = generate_category_md(cat_key, cat_info, cat_items, today)
        file_path = output_dir / f"{cat_key}.md"
        file_path.write_text(content, encoding="utf-8")

        category_stats[cat_key] = len(cat_items)
        logger.info(f"[MD] Generated {cat_key}.md with {len(cat_items)} items")

    # Generate index file
    total = sum(category_stats.values())
    index_content = generate_index_md(today, category_stats, total)
    index_path = output_dir / "README.md"
    index_path.write_text(index_content, encoding="utf-8")

    logger.info(f"[MD] Generated {total} items across {len([v for v in category_stats.values() if v > 0])} categories")
    logger.info(f"[MD] Output directory: {output_dir}")

    return category_stats
