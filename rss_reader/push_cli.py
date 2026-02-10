from __future__ import annotations

import argparse

from .notifier_config import add_notifier_args, notifier_from_args
from .outbox import load_outbox
from .push import push_entries


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Send notifications for new RSS entries.")
    parser.add_argument(
        "--outbox",
        default=".state/outbox.json",
        help="Path to outbox JSON produced by the reader.",
    )
    parser.add_argument(
        "--sent",
        default=".state/sent.json",
        help="Where to store sent entry ids.",
    )
    parser.add_argument("--limit", type=int, default=None, help="Max entries to push.")
    add_notifier_args(parser)
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    entries, errors = load_outbox(args.outbox)
    if errors:
        print(f"outbox errors: {len(errors)}")

    if not entries:
        print("no entries to push")
        return 0

    try:
        notifier = notifier_from_args(args)
    except ValueError as exc:
        print(str(exc))
        return 2
    result = push_entries(entries, notifier, args.sent, limit=args.limit)

    print(f"sent: {result.sent}")
    print(f"skipped: {result.skipped}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
