"""CLI for extracting and saving article content as Markdown."""

from __future__ import annotations

import argparse
from pathlib import Path

from .content_extractor import ContentExtractor, ExtractedContent, MarkdownWriter
from .opml import load_opml
from .parser import Entry, parse_feed
from .fetcher import fetch_url


def build_parser() -> argparse.ArgumentParser:
    """Build command line argument parser."""
    parser = argparse.ArgumentParser(
        description="Extract and save RSS article content as Markdown"
    )
    parser.add_argument(
        "--opml",
        type=str,
        default="feeds.opml",
        help="Path to OPML file with RSS subscriptions",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="articles",
        help="Directory to save Markdown files",
    )
    parser.add_argument(
        "--limit-feeds",
        type=int,
        default=None,
        help="Limit number of feeds to process (for testing)",
    )
    parser.add_argument(
        "--per-feed",
        type=int,
        default=20,
        help="Max entries per feed to process",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=30.0,
        help="HTTP timeout in seconds",
    )
    parser.add_argument(
        "--min-length",
        type=int,
        default=500,
        help="Minimum RSS summary length to skip full extraction (chars)",
    )
    parser.add_argument(
        "--force-extract",
        action="store_true",
        help="Extract full content even if RSS has long summary",
    )
    return parser


def should_extract_full_content(entry: Entry, min_length: int, force: bool) -> bool:
    """Determine if we should extract full content from the webpage."""
    if force:
        return True
    # If summary is short, we probably need full content
    return len(entry.summary or "") < min_length


def main() -> None:
    """Main entry point."""
    parser = build_parser()
    args = parser.parse_args()

    extractor = ContentExtractor(timeout=args.timeout)
    writer = MarkdownWriter(args.output_dir)

    feeds = load_opml(args.opml)
    if args.limit_feeds:
        feeds = feeds[:args.limit_feeds]

    total_entries = 0
    total_extracted = 0
    errors = []

    for feed in feeds:
        print(f"Processing: {feed.title}")
        try:
            fetched = fetch_url(feed.xml_url, timeout=args.timeout)
            entries = parse_feed(fetched.content, feed.xml_url, feed.title)
        except Exception as e:
            error_msg = f"{feed.xml_url}: {e}"
            errors.append(error_msg)
            print(f"  Error: {error_msg}")
            continue

        for entry in entries[:args.per_feed]:
            total_entries += 1

            # Check if we need to extract full content
            if should_extract_full_content(entry, args.min_length, args.force_extract):
                try:
                    print(f"  Extracting: {entry.title[:60]}...")
                    content = extractor.extract(entry.link)

                    # Create new Entry with content
                    entry_with_content = Entry(
                        entry_id=entry.entry_id,
                        title=content.title or entry.title,
                        link=entry.link,
                        published=entry.published,
                        summary=entry.summary,
                        feed_title=entry.feed_title,
                        feed_url=entry.feed_url,
                        content=content.content,
                    )

                    filepath = writer.write(entry_with_content, content)
                    total_extracted += 1
                    print(f"    Saved: {filepath}")

                except Exception as e:
                    error_msg = f"{entry.link}: {e}"
                    errors.append(error_msg)
                    print(f"    Error: {error_msg}")
            else:
                # RSS has enough content, just save it
                content = ExtractedContent(
                    title=entry.title,
                    content=entry.summary or entry.content,
                    author="",
                    url=entry.link,
                )
                entry_with_content = Entry(
                    entry_id=entry.entry_id,
                    title=entry.title,
                    link=entry.link,
                    published=entry.published,
                    summary=entry.summary,
                    feed_title=entry.feed_title,
                    feed_url=entry.feed_url,
                    content=entry.summary,
                )
                filepath = writer.write(entry_with_content, content)
                total_extracted += 1
                print(f"  Saved (RSS): {entry.title[:60]}...")

    print()
    print("=" * 50)
    print(f"Total entries processed: {total_entries}")
    print(f"Total saved: {total_extracted}")
    print(f"Errors: {len(errors)}")
    if errors:
        print("\nErrors:")
        for error in errors[:10]:  # Show first 10 errors
            print(f"  - {error}")
        if len(errors) > 10:
            print(f"  ... and {len(errors) - 10} more")


if __name__ == "__main__":
    main()
