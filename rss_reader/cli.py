from __future__ import annotations

import argparse
from pathlib import Path

from .reader import read_feeds
from .outbox import write_outbox


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Read RSS/Atom feeds from an OPML file.")
    parser.add_argument("--opml", default="test_rss.opml", help="Path to OPML file.")
    parser.add_argument(
        "--state",
        default=".state/seen.json",
        help="Path to JSON file that stores seen entry ids.",
    )
    parser.add_argument(
        "--out",
        default=".state/outbox.json",
        help="Where to write the new entries JSON.",
    )
    parser.add_argument("--per-feed", type=int, default=20, help="Max entries per feed to scan.")
    parser.add_argument("--limit-feeds", type=int, default=None, help="Limit number of feeds.")
    parser.add_argument("--timeout", type=float, default=15.0, help="HTTP timeout (seconds).")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    result = read_feeds(
        opml_path=Path(args.opml),
        state_path=Path(args.state),
        per_feed=args.per_feed,
        limit_feeds=args.limit_feeds,
        timeout=args.timeout,
    )

    write_outbox(result.entries, result.errors, Path(args.out))

    print(f"new entries: {len(result.entries)}")
    if result.errors:
        print(f"errors: {len(result.errors)}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
