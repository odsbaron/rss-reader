from __future__ import annotations

import argparse
import os

from .notifiers import EmailNotifier, FormatConfig, StdoutNotifier, TelegramNotifier, WebhookNotifier


def add_notifier_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--notifier",
        default="stdout",
        choices=["stdout", "webhook", "telegram", "smtp"],
        help="Where to send notifications.",
    )
    parser.add_argument("--webhook-url", default=None)
    parser.add_argument("--webhook-token", default=None)
    parser.add_argument(
        "--webhook-include-text",
        action="store_true",
        help="Include formatted text in webhook payload.",
    )
    parser.add_argument("--telegram-token", default=None)
    parser.add_argument("--telegram-chat-id", default=None)
    parser.add_argument("--smtp-host", default=None)
    parser.add_argument("--smtp-port", type=int, default=None)
    parser.add_argument("--smtp-user", default=None)
    parser.add_argument("--smtp-password", default=None)
    parser.add_argument("--smtp-from", default=None)
    parser.add_argument("--smtp-to", default=None)
    parser.add_argument("--smtp-no-tls", action="store_true", help="Disable SMTP STARTTLS.")
    add_format_args(parser)


def add_format_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--format-template",
        default=None,
        help="Format template with {feed} {title} {link} {published} {summary}.",
    )
    parser.add_argument(
        "--summary-max-chars",
        type=int,
        default=280,
        help="Max summary characters (0 to disable truncation).",
    )
    parser.add_argument("--no-summary", action="store_true", help="Exclude summary text.")
    parser.add_argument("--include-published", action="store_true", help="Include published time.")
    parser.add_argument("--no-feed", action="store_true", help="Exclude feed name.")


def format_config_from_args(args: argparse.Namespace) -> FormatConfig:
    return FormatConfig(
        include_summary=not args.no_summary,
        summary_max_chars=args.summary_max_chars,
        include_published=args.include_published,
        include_feed=not args.no_feed,
        template=args.format_template,
    )


def notifier_from_args(args: argparse.Namespace):
    kind = args.notifier
    format_config = format_config_from_args(args)

    if kind == "stdout":
        return StdoutNotifier(format_config=format_config)

    if kind == "webhook":
        url = args.webhook_url or os.getenv("WEBHOOK_URL")
        token = args.webhook_token or os.getenv("WEBHOOK_TOKEN")
        if not url:
            raise ValueError("webhook notifier requires --webhook-url or WEBHOOK_URL")
        return WebhookNotifier(
            url=url,
            token=token,
            include_text=args.webhook_include_text,
            format_config=format_config,
        )

    if kind == "telegram":
        token = args.telegram_token or os.getenv("TELEGRAM_TOKEN")
        chat_id = args.telegram_chat_id or os.getenv("TELEGRAM_CHAT_ID")
        if not token or not chat_id:
            raise ValueError("telegram notifier requires --telegram-token/--telegram-chat-id or TELEGRAM_TOKEN/TELEGRAM_CHAT_ID")
        return TelegramNotifier(bot_token=token, chat_id=chat_id, format_config=format_config)

    if kind == "smtp":
        host = args.smtp_host or os.getenv("SMTP_HOST")
        port = args.smtp_port or int(os.getenv("SMTP_PORT", "587"))
        username = args.smtp_user or os.getenv("SMTP_USER")
        password = args.smtp_password or os.getenv("SMTP_PASSWORD")
        from_addr = args.smtp_from or os.getenv("SMTP_FROM")
        to_addr = args.smtp_to or os.getenv("SMTP_TO")
        if not host or not from_addr or not to_addr:
            raise ValueError("smtp notifier requires host/from/to (SMTP_HOST/SMTP_FROM/SMTP_TO)")
        use_tls = not args.smtp_no_tls
        return EmailNotifier(
            host=host,
            port=port,
            from_addr=from_addr,
            to_addr=to_addr,
            username=username,
            password=password,
            use_tls=use_tls,
            format_config=format_config,
        )

    raise ValueError(f"unknown notifier: {kind}")
