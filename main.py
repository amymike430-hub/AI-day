"""
AI News Collector - Main Entry Point
Collects, processes, and publishes daily AI news to GitHub.

Usage:
    python main.py          # Run full collection pipeline
    python main.py --test   # Run with limited sources for testing
    python main.py --push   # Only push existing files to GitHub
"""

import asyncio
import argparse
import logging
import sys
import time
from datetime import datetime
from pathlib import Path

# Setup logging
def setup_logging():
    """Configure logging to file and console."""
    import config

    log_file = config.LOGS_DIR / f"{datetime.now().strftime('%Y-%m-%d')}.log"

    # Create a stream handler that handles encoding issues
    class SafeStreamHandler(logging.StreamHandler):
        def emit(self, record):
            try:
                msg = self.format(record)
                # Replace emojis that can't be encoded
                stream = self.stream
                try:
                    stream.write(msg + self.terminator)
                except UnicodeEncodeError:
                    # Remove emojis and special characters
                    import re
                    msg = re.sub(r'[\U0001F000-\U0001F9FF\U00002702-\U000027B0\U0001FA00-\U0001FA6F\U0001FA70-\U0001FAFF]', '', msg)
                    stream.write(msg + self.terminator)
                self.flush()
            except Exception:
                self.handleError(record)

    logging.basicConfig(
        level=getattr(logging, config.LOG_LEVEL),
        format=config.LOG_FORMAT,
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            SafeStreamHandler(sys.stdout)
        ]
    )
    return logging.getLogger(__name__)


async def collect_all_sources(test_mode: bool = False):
    """
    Collect news from all sources concurrently.
    Returns combined list of news items.
    """
    logger = logging.getLogger(__name__)
    logger.info("=" * 50)
    logger.info("Starting news collection...")

    all_items = []

    # Import collectors
    from sources.rss_collector import collect_all_rss
    from sources.hackernews import collect_hackernews
    from sources.reddit import collect_reddit
    from sources.arxiv_collector import collect_arxiv
    from sources.newsapi_collector import collect_newsapi
    from sources.chinese_sources import collect_chinese_sources

    if test_mode:
        # In test mode, only use RSS (fastest)
        logger.info("[Test Mode] Using RSS sources only")
        rss_items = await collect_all_rss()
        all_items.extend(rss_items)
    else:
        # Full mode: collect from all sources concurrently
        logger.info("[Full Mode] Collecting from all sources...")

        tasks = [
            ("RSS", collect_all_rss()),
            ("HackerNews", collect_hackernews()),
            ("Reddit", collect_reddit()),
            ("ArXiv", collect_arxiv()),
            ("NewsAPI", collect_newsapi()),
            ("Chinese", collect_chinese_sources()),
        ]

        results = await asyncio.gather(
            *[task for _, task in tasks],
            return_exceptions=True
        )

        for (name, _), result in zip(tasks, results):
            if isinstance(result, Exception):
                logger.error(f"[{name}] Failed: {result}")
            elif isinstance(result, list):
                all_items.extend(result)
                logger.info(f"[{name}] Collected {len(result)} items")

    logger.info(f"Total raw items collected: {len(all_items)}")
    return all_items


def process_items(items):
    """Process news items through the pipeline: dedup, translate, categorize, summarize."""
    import config
    from processors.deduplicator import deduplicate
    from processors.translator import translate_batch
    from processors.categorizer import categorize_all
    from processors.summarizer import process_summaries

    logger = logging.getLogger(__name__)
    logger.info("=" * 50)
    logger.info("Processing items...")

    # Step 1: Deduplication
    logger.info("[Step 1/4] Deduplication...")
    items = deduplicate(items)
    logger.info(f"  -> {len(items)} items after dedup")

    # Step 2: Limit to max items
    if len(items) > config.MAX_NEWS_PER_DAY:
        logger.info(f"[Limit] Reducing from {len(items)} to {config.MAX_NEWS_PER_DAY} items")
        # Sort by date (newest first) and limit
        items.sort(key=lambda x: x.get("date", ""), reverse=True)
        items = items[:config.MAX_NEWS_PER_DAY]

    # Step 3: Translation
    logger.info("[Step 2/4] Translation...")
    items = asyncio.run(translate_batch(items))

    # Step 4: Categorization
    logger.info("[Step 3/4] Categorization...")
    items = categorize_all(items)

    # Step 5: Summary processing
    logger.info("[Step 4/4] Summary processing...")
    items = process_summaries(items)

    logger.info(f"Final processed items: {len(items)}")
    return items


def generate_output(items):
    """Generate Markdown output files."""
    from output.md_generator import generate_markdown_files

    logger = logging.getLogger(__name__)
    logger.info("=" * 50)
    logger.info("Generating Markdown files...")

    stats = generate_markdown_files(items)
    return stats


def push_to_github():
    """Commit and push changes to GitHub."""
    import config
    from git import Repo, GitCommandError

    logger = logging.getLogger(__name__)
    logger.info("=" * 50)
    logger.info("Pushing to GitHub...")

    try:
        repo = Repo(config.BASE_DIR)

        # Check if remote exists
        if "origin" not in [remote.name for remote in repo.remotes]:
            logger.info("[Git] Adding remote origin...")
            repo.create_remote("origin", config.GITHUB_URL)
        else:
            # Update remote URL with token
            origin = repo.remote("origin")
            origin.set_url(config.GITHUB_URL)

        # Stage all changes
        repo.git.add(A=True)

        # Check if there are changes to commit
        if not repo.is_dirty(untracked_files=True):
            logger.info("[Git] No changes to commit")
            return True

        # Commit
        today = datetime.now().strftime("%Y-%m-%d")
        commit_msg = f"AI News Update - {today}"
        repo.index.commit(commit_msg)
        logger.info(f"[Git] Committed: {commit_msg}")

        # Push
        origin = repo.remote("origin")
        origin.push(refspec="main:main")
        logger.info("[Git] Pushed to GitHub successfully!")

        return True

    except GitCommandError as e:
        logger.error(f"[Git] Git error: {e}")
        return False
    except Exception as e:
        logger.error(f"[Git] Error: {e}")
        return False


def send_notification(stats: dict):
    """Send Windows notification about completion."""
    from notifier.windows_notify import notify_collection_complete, notify_error

    total = sum(stats.values()) if stats else 0
    notify_collection_complete(total, stats)


def run_pipeline(test_mode: bool = False, push_only: bool = False):
    """Run the complete news collection pipeline."""
    logger = setup_logging()
    start_time = time.time()

    logger.info("🤖 AI News Collector Started")
    logger.info(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info(f"Mode: {'Test' if test_mode else 'Full'}")

    try:
        if push_only:
            # Only push existing files
            success = push_to_github()
            if success:
                logger.info("Push completed successfully!")
            return

        # Step 1: Collect from all sources
        items = asyncio.run(collect_all_sources(test_mode))

        if not items:
            logger.warning("No items collected!")
            from notifier.windows_notify import show_notification
            show_notification("📰 AI 新闻", "今日未采集到新闻")
            return

        # Step 2: Process items
        items = process_items(items)

        # Step 3: Generate output
        stats = generate_output(items)

        # Step 4: Push to GitHub
        push_success = push_to_github()

        # Step 5: Send notification
        send_notification(stats)

        # Summary
        elapsed = time.time() - start_time
        total = sum(stats.values())
        logger.info("=" * 50)
        logger.info(f"✅ Pipeline completed in {elapsed:.1f} seconds")
        logger.info(f"📰 Total news items: {total}")
        logger.info(f"📤 GitHub push: {'Success' if push_success else 'Failed'}")

    except Exception as e:
        logger.error(f"❌ Pipeline failed: {e}", exc_info=True)
        from notifier.windows_notify import notify_error
        notify_error(str(e))
        sys.exit(1)


def main():
    """Parse arguments and run the pipeline."""
    parser = argparse.ArgumentParser(
        description="AI News Collector - Daily AI news aggregation tool"
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Run in test mode (RSS sources only, faster)"
    )
    parser.add_argument(
        "--push",
        action="store_true",
        help="Only push existing files to GitHub"
    )
    parser.add_argument(
        "--no-push",
        action="store_true",
        help="Skip pushing to GitHub"
    )

    args = parser.parse_args()

    if args.push:
        run_pipeline(push_only=True)
    else:
        run_pipeline(test_mode=args.test)


if __name__ == "__main__":
    main()
