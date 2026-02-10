"""Extract article content from web pages and save as Markdown."""

from __future__ import annotations

import html
import re
import urllib.parse
from dataclasses import dataclass
from pathlib import Path
from typing import ClassVar

from bs4 import BeautifulSoup, NavigableString, Tag

from .fetcher import fetch_url


@dataclass
class ExtractedContent:
    """Extracted article content with metadata."""

    title: str
    content: str  # Markdown formatted content
    author: str = ""
    url: str = ""

    @classmethod
    def from_entry_dict(cls, entry_dict: dict) -> "ExtractedContent":
        """Create ExtractedContent from an entry dict (when RSS has full content)."""
        return cls(
            title=entry_dict.get("title", ""),
            content=entry_dict.get("summary", "") or entry_dict.get("content", ""),
            author="",
            url=entry_dict.get("link", ""),
        )


class ContentExtractor:
    """Extract main content from web pages and convert to Markdown."""

    # Patterns that indicate main content areas
    CONTENT_SELECTORS: ClassVar[list[str]] = [
        "article",
        "[role='main']",
        "main",
        ".post",
        ".entry",
        ".article",
        ".content",
        ".post-content",
        ".entry-content",
        ".article-content",
        "#content",
        "#main",
        "#post",
    ]

    # Elements to remove (noise)
    SKIP_SELECTORS: ClassVar[list[str]] = [
        "nav",
        "footer",
        "header",
        "aside",
        ".sidebar",
        ".navigation",
        ".comments",
        ".comment",
        ".related",
        ".share",
        ".social",
        ".advertisement",
        ".ads",
        "script",
        "style",
        "noscript",
        "iframe",
        ".navigation",
        ".breadcrumb",
        ".pagination",
        "form",
    ]

    # Minimal content length (in chars) to consider a section as main content
    MIN_CONTENT_LENGTH: ClassVar[int] = 200

    def __init__(self, timeout: float = 30.0):
        self.timeout = timeout

    def extract(self, url: str) -> ExtractedContent:
        """Extract content from a web page."""
        fetched = fetch_url(url, timeout=self.timeout)
        soup = BeautifulSoup(fetched.content, "html.parser")

        # Remove script and style elements first
        for elem in soup("script") + soup("style"):
            elem.decompose()

        # Extract title
        title = self._extract_title(soup, url)

        # Extract author if available
        author = self._extract_author(soup)

        # Find main content
        main_content = self._find_main_content(soup)

        # Convert to Markdown
        markdown = self._to_markdown(main_content, url)

        return ExtractedContent(
            title=title,
            content=markdown,
            author=author,
            url=url,
        )

    def _extract_title(self, soup: BeautifulSoup, url: str) -> str:
        """Extract the article title."""
        # Try og:title
        og_title = soup.find("meta", property="og:title")
        if og_title and og_title.get("content"):
            return html.unescape(og_title["content"])

        # Try h1
        h1 = soup.find("h1")
        if h1:
            return html.unescape(h1.get_text().strip())

        # Try title tag
        title_tag = soup.find("title")
        if title_tag:
            title = html.unescape(title_tag.get_text().strip())
            # Remove site name suffix like " | My Site"
            title = re.split(r"\s*[—|\-:]\s*", title)[0]
            return title

        # Fallback to URL
        return url

    def _extract_author(self, soup: BeautifulSoup) -> str:
        """Extract the author name."""
        # Try meta author
        meta_author = soup.find("meta", attrs={"name": "author"})
        if meta_author and meta_author.get("content"):
            return html.unescape(meta_author["content"])

        # Try byline class patterns
        for cls in ["author", "byline", "post-author", "entry-author"]:
            elem = soup.find(class_=cls)
            if elem:
                text = elem.get_text().strip()
                # Clean up common patterns like "By John Doe" or "Posted by John"
                text = re.sub(r"^(by|posted by|author)\s*", "", text, flags=re.IGNORECASE)
                if text and len(text) < 100:  # Sanity check
                    return text

        return ""

    def _find_main_content(self, soup: BeautifulSoup) -> Tag | NavigableString:
        """Find the main content element."""
        # Try to find by selector
        for selector in self.CONTENT_SELECTORS:
            main = soup.select_one(selector)
            if main:
                # Clone to avoid modifying original
                content = main.__copy__()

                # Remove noise elements
                for skip_selector in self.SKIP_SELECTORS:
                    for elem in content.select(skip_selector):
                        elem.decompose()

                text = content.get_text()
                if len(text) >= self.MIN_CONTENT_LENGTH:
                    return content

        # Fallback: use body and remove noise
        body = soup.find("body")
        if body:
            content = body.__copy__()
            for skip_selector in self.SKIP_SELECTORS:
                for elem in content.select(skip_selector):
                    elem.decompose()
            return content

        # Last resort
        return soup

    def _to_markdown(self, element: Tag | NavigableString, base_url: str) -> str:
        """Convert HTML element to Markdown."""
        if isinstance(element, NavigableString):
            return str(element).strip()

        lines: list[str] = []
        current_list: list[str] = []

        def process_node(node: Tag | NavigableString, depth: int = 0) -> None:
            nonlocal current_list

            if isinstance(node, NavigableString):
                text = str(node).strip()
                if text:
                    current_list.append(text)
                return

            if node.name == "p":
                # Flush any accumulated text
                if current_list:
                    lines.append(" ".join(current_list))
                    current_list = []
                # Process children
                for child in node.children:
                    process_node(child, depth)
                if current_list:
                    lines.append(" ".join(current_list))
                    current_list = []
                lines.append("")  # Blank line after paragraph

            elif node.name == "br":
                if current_list:
                    lines.append(" ".join(current_list))
                    current_list = []

            elif node.name in ("h1", "h2", "h3", "h4", "h5", "h6"):
                if current_list:
                    lines.append(" ".join(current_list))
                    current_list = []
                level = int(node.name[1])
                prefix = "#" * level
                text = node.get_text().strip()
                if text:
                    lines.append(f"{prefix} {text}")
                    lines.append("")

            elif node.name in ("ul", "ol"):
                if current_list:
                    lines.append(" ".join(current_list))
                    current_list = []
                is_ordered = node.name == "ol"
                idx = 1
                for li in node.find_all("li", recursive=False):
                    text = li.get_text().strip()
                    if text:
                        if is_ordered:
                            lines.append(f"{idx}. {text}")
                        else:
                            lines.append(f"- {text}")
                        idx += 1
                lines.append("")

            elif node.name in ("strong", "b"):
                text = node.get_text().strip()
                if text:
                    current_list.append(f"**{text}**")

            elif node.name in ("em", "i"):
                text = node.get_text().strip()
                if text:
                    current_list.append(f"*{text}*")

            elif node.name == "code":
                text = node.get_text().strip()
                current_list.append(f"`{text}`")

            elif node.name == "pre":
                if current_list:
                    lines.append(" ".join(current_list))
                    current_list = []
                code = node.get_text()
                lines.append("```")
                lines.append(code.rstrip())
                lines.append("```")
                lines.append("")

            elif node.name == "blockquote":
                if current_list:
                    lines.append(" ".join(current_list))
                    current_list = []
                text = node.get_text().strip()
                for line in text.split("\n"):
                    lines.append(f"> {line}")
                lines.append("")

            elif node.name == "a":
                href = node.get("href", "")
                text = node.get_text().strip()
                if href:
                    # Make absolute URL
                    if href.startswith("/"):
                        parsed = urllib.parse.urlparse(base_url)
                        href = f"{parsed.scheme}://{parsed.netloc}{href}"
                    elif not href.startswith("http"):
                        href = urllib.parse.urljoin(base_url, href)
                    current_list.append(f"[{text}]({href})")
                else:
                    current_list.append(text)

            elif node.name == "img":
                src = node.get("src", "")
                alt = node.get("alt", "")
                if src:
                    if src.startswith("/"):
                        parsed = urllib.parse.urlparse(base_url)
                        src = f"{parsed.scheme}://{parsed.netloc}{src}"
                    elif not src.startswith("http"):
                        src = urllib.parse.urljoin(base_url, src)
                    lines.append(f"![{alt}]({src})")

            else:
                # Process other elements normally
                for child in node.children:
                    process_node(child, depth)

        process_node(element)

        # Flush any remaining text
        if current_list:
            lines.append(" ".join(current_list))

        # Clean up multiple blank lines
        result = "\n".join(lines)
        result = re.sub(r"\n{3,}", "\n\n", result)
        return result.strip()


def extract_from_url(url: str, timeout: float = 30.0) -> ExtractedContent:
    """Convenience function to extract content from a URL."""
    extractor = ContentExtractor(timeout=timeout)
    return extractor.extract(url)


class MarkdownWriter:
    """Write extracted content to Markdown files."""

    def __init__(self, output_dir: str | Path):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def write(self, entry: "Entry", content: ExtractedContent) -> Path:
        """Write entry content to a Markdown file."""
        # Generate safe filename
        safe_title = self._sanitize_filename(entry.title or "untitled")
        timestamp = entry.published[:10] if entry.published else "unknown"

        # Create per-feed subdirectory
        safe_feed = self._sanitize_filename(entry.feed_title or "unknown")
        feed_dir = self.output_dir / safe_feed
        feed_dir.mkdir(exist_ok=True)

        # Generate filename (ensure uniqueness)
        base_name = f"{timestamp}_{safe_title}"
        filename = base_name + ".md"
        counter = 1
        while (feed_dir / filename).exists():
            filename = f"{base_name}_{counter}.md"
            counter += 1

        filepath = feed_dir / filename

        # Write Markdown content with metadata
        metadata = self._format_metadata(entry, content)
        full_content = f"{metadata}\n\n{content.content}"

        filepath.write_text(full_content, encoding="utf-8")
        return filepath

    def _sanitize_filename(self, name: str) -> str:
        """Remove/replace characters unsafe for filenames."""
        # Remove or replace unsafe characters
        name = re.sub(r'[<>:"/\\|?*]', "", name)
        # Replace spaces with underscores
        name = re.sub(r"\s+", "_", name)
        # Remove leading/trailing dots and spaces
        name = name.strip(". ")
        # Limit length
        if len(name) > 100:
            name = name[:100]
        return name or "unnamed"

    def _format_metadata(
        self, entry: "Entry", content: ExtractedContent
    ) -> str:
        """Format YAML front matter metadata."""
        lines = ["---"]
        lines.append(f"title: {self._escape_yaml(entry.title)}")
        lines.append(f"feed: {self._escape_yaml(entry.feed_title)}")
        lines.append(f"link: {entry.link}")

        if entry.published:
            lines.append(f"published: {entry.published}")
        if content.author:
            lines.append(f"author: {self._escape_yaml(content.author)}")
        if entry.entry_id:
            lines.append(f"id: {entry.entry_id}")

        lines.append("---")
        return "\n".join(lines)

    def _escape_yaml(self, value: str) -> str:
        """Escape special YAML characters."""
        if not value:
            return '""'
        # Quote if contains special characters
        if any(c in value for c in ':"{}[]'):
            return f'"{value}"'
        return value
