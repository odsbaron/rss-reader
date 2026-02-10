from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable
import hashlib
import xml.etree.ElementTree as ET


@dataclass(frozen=True)
class Entry:
    entry_id: str
    title: str
    link: str
    published: str
    summary: str
    feed_title: str
    feed_url: str
    # Optional: full content (extracted from webpage if RSS doesn't have it)
    content: str = ""


def _strip_ns(tag: str) -> str:
    if "}" in tag:
        return tag.split("}", 1)[1]
    return tag


def _text(elem: ET.Element | None) -> str:
    if elem is None or elem.text is None:
        return ""
    return elem.text.strip()


def _find_first_text(node: ET.Element, tags: Iterable[str]) -> str:
    for tag in tags:
        elem = node.find(tag)
        if elem is not None and elem.text:
            return elem.text.strip()
    return ""


def _entry_key(title: str, link: str, published: str, fallback: str) -> str:
    raw = "|".join([title, link, published, fallback]).encode("utf-8")
    return hashlib.sha1(raw).hexdigest()


def _rss_entries(root: ET.Element, feed_title: str, feed_url: str) -> list[Entry]:
    channel = root.find("channel")
    items = []
    if channel is not None:
        items = channel.findall("item")

    entries: list[Entry] = []
    for item in items:
        title = _find_first_text(item, ["title"]) or ""
        link = _find_first_text(item, ["link"]) or ""
        guid = _find_first_text(item, ["guid"]) or ""
        published = _find_first_text(item, ["pubDate", "date"]) or ""
        summary = _find_first_text(
            item,
            [
                "description",
                "{http://purl.org/rss/1.0/modules/content/}encoded",
            ],
        )
        entry_id = guid or link or _entry_key(title, link, published, feed_url)
        entries.append(
            Entry(
                entry_id=entry_id,
                title=title,
                link=link,
                published=published,
                summary=summary,
                feed_title=feed_title,
                feed_url=feed_url,
            )
        )

    return entries


def _atom_entries(root: ET.Element, feed_title: str, feed_url: str) -> list[Entry]:
    entries: list[Entry] = []
    for entry in root.findall("{http://www.w3.org/2005/Atom}entry") + root.findall("entry"):
        title = _find_first_text(entry, ["{http://www.w3.org/2005/Atom}title", "title"]) or ""
        entry_id = _find_first_text(entry, ["{http://www.w3.org/2005/Atom}id", "id"]) or ""
        published = _find_first_text(
            entry,
            [
                "{http://www.w3.org/2005/Atom}published",
                "{http://www.w3.org/2005/Atom}updated",
                "published",
                "updated",
            ],
        )
        summary = _find_first_text(
            entry,
            [
                "{http://www.w3.org/2005/Atom}summary",
                "{http://www.w3.org/2005/Atom}content",
                "summary",
                "content",
            ],
        )

        link = ""
        links = entry.findall("{http://www.w3.org/2005/Atom}link") + entry.findall("link")
        for link_elem in links:
            rel = link_elem.attrib.get("rel", "alternate")
            href = link_elem.attrib.get("href", "")
            if rel == "alternate" and href:
                link = href
                break
        if not link and links:
            link = links[0].attrib.get("href", "")

        if not entry_id:
            entry_id = link or _entry_key(title, link, published, feed_url)

        entries.append(
            Entry(
                entry_id=entry_id,
                title=title,
                link=link,
                published=published,
                summary=summary,
                feed_title=feed_title,
                feed_url=feed_url,
            )
        )

    return entries


def parse_feed(content: bytes, feed_url: str, fallback_title: str) -> list[Entry]:
    try:
        import feedparser  # type: ignore

        parsed = feedparser.parse(content)
        feed_title = parsed.feed.get("title", "") or fallback_title
        entries: list[Entry] = []
        for item in parsed.entries:
            entry_id = item.get("id") or item.get("guid") or item.get("link") or ""
            title = item.get("title", "") or ""
            link = item.get("link", "") or ""
            published = item.get("published", "") or item.get("updated", "") or ""
            summary = item.get("summary", "") or item.get("description", "") or ""
            if not entry_id:
                entry_id = _entry_key(title, link, published, feed_url)
            entries.append(
                Entry(
                    entry_id=entry_id,
                    title=title,
                    link=link,
                    published=published,
                    summary=summary,
                    feed_title=feed_title,
                    feed_url=feed_url,
                )
            )
        return entries
    except Exception:
        pass

    root = ET.fromstring(content)
    tag = _strip_ns(root.tag)

    feed_title = fallback_title
    if tag == "rss" or tag == "RDF":
        channel = root.find("channel")
        if channel is not None:
            feed_title = _find_first_text(channel, ["title"]) or fallback_title
        return _rss_entries(root, feed_title, feed_url)
    if tag == "feed":
        feed_title = _find_first_text(
            root,
            ["{http://www.w3.org/2005/Atom}title", "title"],
        ) or fallback_title
        return _atom_entries(root, feed_title, feed_url)

    return []
