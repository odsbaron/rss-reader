from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable
import xml.etree.ElementTree as ET


@dataclass(frozen=True)
class FeedConfig:
    title: str
    xml_url: str
    html_url: str


def _iter_outlines(root: ET.Element) -> Iterable[ET.Element]:
    for outline in root.findall(".//outline"):
        yield outline


def load_opml(path: str | Path) -> list[FeedConfig]:
    tree = ET.parse(path)
    root = tree.getroot()

    feeds: list[FeedConfig] = []
    for outline in _iter_outlines(root):
        xml_url = outline.attrib.get("xmlUrl")
        if not xml_url:
            continue
        title = outline.attrib.get("title") or outline.attrib.get("text") or ""
        html_url = outline.attrib.get("htmlUrl") or ""
        feeds.append(FeedConfig(title=title, xml_url=xml_url, html_url=html_url))

    return feeds
