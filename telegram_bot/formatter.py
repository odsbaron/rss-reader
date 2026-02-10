"""RSS 文章格式化器，用于 Telegram 推送"""

from dataclasses import dataclass
from typing import Any


@dataclass
class RSSFormatter:
    """RSS 文章格式化器"""

    include_feed: bool = True
    include_published: bool = False
    summary_max_chars: int = 280
    use_html: bool = True
    show_preview: bool = False

    def format(self, entry: dict[str, Any]) -> str:
        """
        格式化 RSS 条目

        Args:
            entry: 包含 title, link, summary, feed_title, published 等字段的字典

        Returns:
            格式化后的文本
        """
        title = entry.get("title", "(无标题)")
        link = entry.get("link", "")
        feed_title = entry.get("feed_title", "")
        published = entry.get("published", "")
        summary = entry.get("summary", "")

        # 构建标题行
        if self.include_feed and feed_title:
            title_line = f"<b>[{feed_title}]</b> {title}"
        else:
            title_line = f"<b>{title}</b>"

        # 使用 HTML 格式
        if self.use_html:
            lines = [title_line, f"<a href=\"{link}\">{link}</a>"]

            if self.include_published and published:
                lines.insert(1, f"📅 {published}")

            # 处理摘要
            if summary:
                summary = self._clean_html(summary)
                if self.summary_max_chars > 0 and len(summary) > self.summary_max_chars:
                    summary = summary[: self.summary_max_chars - 3] + "..."
                if summary.strip():
                    lines.append(f"\n{summary}")
        else:
            # 纯文本格式
            lines = [title_line, link]

            if self.include_published and published:
                lines.insert(1, f"Published: {published}")

            if summary:
                summary = self._clean_html(summary)
                if self.summary_max_chars > 0 and len(summary) > self.summary_max_chars:
                    summary = summary[: self.summary_max_chars - 3] + "..."
                if summary.strip():
                    lines.append(f"\n{summary}")

        return "\n".join(lines)

    def _clean_html(self, text: str) -> str:
        """清理 HTML 标签"""
        from html import unescape
        from html.parser import HTMLParser

        class HTMLStripper(HTMLParser):
            def __init__(self):
                super().__init__()
                self.parts = []

            def handle_data(self, data):
                self.parts.append(data)

            def get_data(self):
                return "".join(self.parts)

        if not text:
            return ""

        parser = HTMLStripper()
        parser.feed(unescape(text))
        cleaned = parser.get_data()

        # 合并多余空白
        import re
        return re.sub(r"\s+", " ", cleaned).strip()


@dataclass
class MarkdownFormatter:
    """Markdown 格式化器"""

    include_feed: bool = True
    include_published: bool = False
    summary_max_chars: int = 280
    show_preview: bool = False

    def format(self, entry: dict[str, Any]) -> str:
        """格式化为 Markdown"""
        title = entry.get("title", "(无标题)")
        link = entry.get("link", "")
        feed_title = entry.get("feed_title", "")
        published = entry.get("published", "")
        summary = entry.get("summary", "")

        if self.include_feed and feed_title:
            title_line = f"*[{feed_title}]* {title}"
        else:
            title_line = f"*{title}*"

        lines = [title_line, link]

        if self.include_published and published:
            lines.insert(1, f"📅 {published}")

        if summary:
            summary = self._clean_html(summary)
            if self.summary_max_chars > 0 and len(summary) > self.summary_max_chars:
                summary = summary[: self.summary_max_chars - 3] + "..."
            if summary.strip():
                lines.append(f"\n{summary}")

        return "\n".join(lines)

    def _clean_html(self, text: str) -> str:
        """清理 HTML 标签"""
        from html import unescape
        from html.parser import HTMLParser

        class HTMLStripper(HTMLParser):
            def __init__(self):
                super().__init__()
                self.parts = []

            def handle_data(self, data):
                self.parts.append(data)

            def get_data(self):
                return "".join(self.parts)

        if not text:
            return ""

        parser = HTMLStripper()
        parser.feed(unescape(text))
        import re
        return re.sub(r"\s+", " ", parser.get_data()).strip()
