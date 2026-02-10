from __future__ import annotations

from dataclasses import asdict, dataclass
from email.message import EmailMessage
from html import unescape
from html.parser import HTMLParser
from typing import Protocol
import json
import re
import smtplib
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from .parser import Entry


class Notifier(Protocol):
    def send(self, entries: list[Entry]) -> int:
        ...

@dataclass(frozen=True)
class FormatConfig:
    include_summary: bool = True
    summary_max_chars: int = 280
    include_published: bool = False
    include_feed: bool = True
    template: str | None = None


class _SafeDict(dict):
    def __missing__(self, key: str) -> str:
        return ""


class _HTMLStripper(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        self.parts.append(data)

    def get_data(self) -> str:
        return "".join(self.parts)


def _strip_html(text: str) -> str:
    if not text:
        return ""
    parser = _HTMLStripper()
    parser.feed(unescape(text))
    cleaned = parser.get_data()
    return re.sub(r"\\s+", " ", cleaned).strip()


def format_entry(entry: Entry, config: FormatConfig | None = None) -> str:
    config = config or FormatConfig()
    title = entry.title or "(untitled)"
    link = entry.link or entry.entry_id
    feed = entry.feed_title or entry.feed_url
    published = entry.published or ""

    summary = _strip_html(entry.summary)
    if not config.include_summary:
        summary = ""
    elif config.summary_max_chars > 0 and len(summary) > config.summary_max_chars:
        summary = summary[: max(0, config.summary_max_chars - 3)] + "..."

    if config.template:
        data = _SafeDict(
            {
                "feed": feed,
                "title": title,
                "link": link,
                "published": published,
                "summary": summary,
            }
        )
        return config.template.format_map(data).strip()

    if config.include_feed:
        first_line = f"[{feed}] {title}"
    else:
        first_line = title

    lines = [first_line, link]
    if config.include_published and published:
        lines.insert(1, f"Published: {published}")
    if summary:
        lines.append(summary)

    return "\n".join(lines).strip()


@dataclass
class StdoutNotifier:
    format_config: FormatConfig = FormatConfig()

    def send(self, entries: list[Entry]) -> int:
        for entry in entries:
            print(format_entry(entry, self.format_config))
            print("---")
        return len(entries)


@dataclass
class WebhookNotifier:
    url: str
    token: str | None = None
    timeout: float = 10.0
    include_text: bool = False
    format_config: FormatConfig = FormatConfig()

    def send(self, entries: list[Entry]) -> int:
        payload_dict = {"entries": [asdict(entry) for entry in entries]}
        if self.include_text:
            payload_dict["messages"] = [format_entry(entry, self.format_config) for entry in entries]
        payload = json.dumps(payload_dict).encode("utf-8")
        headers = {"Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        req = Request(self.url, data=payload, headers=headers, method="POST")

        try:
            with urlopen(req, timeout=self.timeout) as resp:
                if 200 <= resp.status < 300:
                    return len(entries)
                raise RuntimeError(f"webhook status {resp.status}")
        except HTTPError as exc:
            raise RuntimeError(f"webhook http error {exc.code}") from exc
        except URLError as exc:
            raise RuntimeError(f"webhook url error: {exc.reason}") from exc


@dataclass
class TelegramNotifier:
    bot_token: str
    chat_id: str
    timeout: float = 10.0
    format_config: FormatConfig = FormatConfig()

    def send(self, entries: list[Entry]) -> int:
        base_url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
        sent = 0
        for entry in entries:
            message = format_entry(entry, self.format_config)
            data = urlencode(
                {
                    "chat_id": self.chat_id,
                    "text": message,
                    "disable_web_page_preview": "true",
                }
            ).encode("utf-8")
            req = Request(base_url, data=data, method="POST")
            try:
                with urlopen(req, timeout=self.timeout) as resp:
                    if 200 <= resp.status < 300:
                        sent += 1
                    else:
                        raise RuntimeError(f"telegram status {resp.status}")
            except HTTPError as exc:
                raise RuntimeError(f"telegram http error {exc.code}") from exc
            except URLError as exc:
                raise RuntimeError(f"telegram url error: {exc.reason}") from exc

        return sent


@dataclass
class EmailNotifier:
    host: str
    port: int
    from_addr: str
    to_addr: str
    username: str | None = None
    password: str | None = None
    use_tls: bool = True
    timeout: float = 10.0
    format_config: FormatConfig = FormatConfig()

    def send(self, entries: list[Entry]) -> int:
        if not entries:
            return 0

        body = "\n\n".join(format_entry(entry, self.format_config) for entry in entries)
        msg = EmailMessage()
        msg["Subject"] = f"RSS digest ({len(entries)})"
        msg["From"] = self.from_addr
        msg["To"] = self.to_addr
        msg.set_content(body)

        with smtplib.SMTP(self.host, self.port, timeout=self.timeout) as smtp:
            if self.use_tls:
                smtp.starttls()
            if self.username:
                smtp.login(self.username, self.password or "")
            smtp.send_message(msg)

        return len(entries)
