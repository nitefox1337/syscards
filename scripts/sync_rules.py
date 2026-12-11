#!/usr/bin/env python3
"""Fetch the published SysCards Google Doc and write chapter HTML to JSON."""
from __future__ import annotations

import json
import re
import sys
import time
import hashlib
from datetime import datetime, timezone
from html import escape
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from bs4 import BeautifulSoup, NavigableString, Tag

SOURCE_URL = "https://docs.google.com/document/d/e/2PACX-1vQjG_do09nFjHMbyFHfLouWaeWPeT6UMjcxfDFQb9TwHIIaZSPUuwQNlErCU5YHKhfqoftbEZOBs-bk/pub"
OUTPUT = "rules-content.json"
CHAPTERS = [
    ("SysCards", "syscards"),
    ("Narration Modes", "narration-modes"),
    ("Core Rules", "core-rules"),
    ("Power, Velocity, Focus", "power-velocity-focus"),
    ("Capability and Efficiency", "capability-efficiency"),
    ("Challenge", "challenge"),
    ("Zones and Resistances", "zones-resistances"),
    ("Dictionary", "dictionary"),
]

ALLOWED_INLINE = {"strong", "b", "em", "i", "u", "sup", "sub", "br"}


def clean_inline(node) -> str:
    if isinstance(node, NavigableString):
        return escape(str(node))
    if not isinstance(node, Tag):
        return ""
    name = node.name.lower()
    inner = "".join(clean_inline(child) for child in node.children)
    if name in ALLOWED_INLINE:
        tag = {"b": "strong", "i": "em"}.get(name, name)
        return f"<{tag}>{inner}</{tag}>" if tag != "br" else "<br>"
    if name == "a":
        return inner
    return inner


def normalized(text: str) -> str:
    text = text.replace("“", '"').replace("”", '"').replace("’", "'")
    text = re.sub(r"^\s*[1-8]\s*[.、:：]?\s*", "", text)
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def identify_chapter(text: str):
    candidate = normalized(text)
    for idx, (title, _anchor) in enumerate(CHAPTERS):
        if candidate == normalized(title):
            return idx
    for idx, (title, _anchor) in enumerate(CHAPTERS):
        target = normalized(title)
        if candidate.startswith(target) and len(candidate) <= len(target) + 8:
            return idx
    return None


def fetch_published_document() -> bytes:
    # A unique query string plus explicit no-cache headers helps prevent a
    # cached copy of Google's published HTML being reused by the runner.
    cache_buster = urlencode({"_syscards_sync": str(time.time_ns())})
    separator = "&" if "?" in SOURCE_URL else "?"
    fetch_url = f"{SOURCE_URL}{separator}{cache_buster}"

    request = Request(
        fetch_url,
        headers={
            "User-Agent": "Mozilla/5.0 SysCardsRulesSync/2.0",
            "Cache-Control": "no-cache, no-store, max-age=0",
            "Pragma": "no-cache",
            "Expires": "0",
        },
    )
    with urlopen(request, timeout=60) as response:
        raw = response.read()
        print(f"Fetched published document: HTTP {response.status}")
        print(f"Final URL: {response.geturl().split('?', 1)[0]}")
        print(f"Downloaded bytes: {len(raw)}")
        print(f"Downloaded SHA-256: {hashlib.sha256(raw).hexdigest()}")
        return raw


def main() -> None:
    raw = fetch_published_document()
    soup = BeautifulSoup(raw, "html.parser")

    root = soup.find(id="contents") or soup.find("div", class_=re.compile(r"doc-content")) or soup.body or soup
    blocks = root.find_all(["h1", "h2", "h3", "h4", "h5", "h6", "p", "li"])

    chapters = [{"title": title, "id": anchor, "html": ""} for title, anchor in CHAPTERS]
    current = None
    found = set()

    for block in blocks:
        text = block.get_text(" ", strip=True)
        if not text:
            continue
        chapter_index = identify_chapter(text)
        if chapter_index is not None:
            current = chapter_index
            found.add(chapter_index)
            continue
        if current is None:
            continue
        if block.name == "li":
            rendered = "<p>• " + "".join(clean_inline(child) for child in block.children) + "</p>"
        else:
            rendered = "<p>" + "".join(clean_inline(child) for child in block.children) + "</p>"
        chapters[current]["html"] += rendered + "\n"

    if len(found) != 8:
        missing = [CHAPTERS[i][0] for i in range(8) if i not in found]
        raise RuntimeError(
            "Could not identify all 8 chapter headings in the published document. "
            "No output was written. Missing: " + ", ".join(missing)
        )
    if any(not chapter["html"].strip() for chapter in chapters):
        raise RuntimeError("At least one chapter was empty; refusing to overwrite the last good sync.")

    payload = {
        "source": SOURCE_URL,
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "chapters": chapters,
    }
    with open(OUTPUT, "w", encoding="utf-8") as output:
        json.dump(payload, output, ensure_ascii=False, indent=2)
        output.write("\n")
    print(f"Synchronized {len(chapters)} chapters into {OUTPUT}")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
