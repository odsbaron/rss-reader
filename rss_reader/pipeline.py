from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path

from .notifier_config import add_notifier_args, notifier_from_args
from .outbox import write_outbox
from .push import PushResult, push_entries
from .reader import ReadResult, read_feeds


@dataclass
class PipelineResult:
    read: ReadResult
    push: PushResult


def run_pipeline(
    *,
    opml_path: str | Path,
    seen_state: str | Path,
    outbox_path: str | Path,
    sent_state: str | Path,
    notifier,
    per_feed: int = 20,
    limit_feeds: int | None = None,
    timeout: float = 15.0,
    push_limit: int | None = None,
) -> PipelineResult:
    read_result = read_feeds(
        opml_path=opml_path,
        state_path=seen_state,
        per_feed=per_feed,
        limit_feeds=limit_feeds,
        timeout=timeout,
    )

    write_outbox(read_result.entries, read_result.errors, outbox_path)
    push_result = push_entries(read_result.entries, notifier, sent_state, limit=push_limit)

    return PipelineResult(read=read_result, push=push_result)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Read RSS feeds and push new entries.")
    parser.add_argument("--opml", default="test_rss.opml", help="Path to OPML file.")
    parser.add_argument(
        "--seen",
        default=".state/seen.json",
        help="Path to JSON file that stores seen entry ids.",
    )
    parser.add_argument(
        "--outbox",
        default=".state/outbox.json",
        help="Where to write new entries JSON.",
    )
    parser.add_argument(
        "--sent",
        default=".state/sent.json",
        help="Where to store sent entry ids.",
    )
    parser.add_argument("--per-feed", type=int, default=20, help="Max entries per feed to scan.")
    parser.add_argument("--limit-feeds", type=int, default=None, help="Limit number of feeds.")
    parser.add_argument("--timeout", type=float, default=15.0, help="HTTP timeout (seconds).")
    parser.add_argument("--push-limit", type=int, default=None, help="Max entries to push.")
    add_notifier_args(parser)
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    try:
        notifier = notifier_from_args(args)
    except ValueError as exc:
        print(str(exc))
        return 2
    result = run_pipeline(
        opml_path=Path(args.opml),
        seen_state=Path(args.seen),
        outbox_path=Path(args.outbox),
        sent_state=Path(args.sent),
        notifier=notifier,
        per_feed=args.per_feed,
        limit_feeds=args.limit_feeds,
        timeout=args.timeout,
        push_limit=args.push_limit,
    )

    print(f"new entries: {len(result.read.entries)}")
    if result.read.errors:
        print(f"errors: {len(result.read.errors)}")
    print(f"sent: {result.push.sent}")
    print(f"skipped: {result.push.skipped}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
